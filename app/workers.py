from __future__ import annotations

import logging
import os
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, Signal, Slot

from .chatlogs import (
    ChatMessage,
    channel_name_from_file,
    discover_channels,
    is_channel_motd,
    is_ignored_market_message,
    read_chat_log_tail,
)
from .matcher import AlertMatcher

LOGGER = logging.getLogger(__name__)
PERFORMANCE_LOGGER = logging.getLogger("pearl.performance")


@dataclass
class WorkerMonitorState:
    path: Path
    offset: int
    mtime_ns: int
    encoding: str = ""
    remainder: str = ""
    seen: set[str] = field(default_factory=set)
    queue: deque[str] = field(default_factory=lambda: deque(maxlen=3000))

    def remember(self, fingerprint: str) -> None:
        if fingerprint in self.seen:
            return
        if len(self.queue) == self.queue.maxlen:
            oldest = self.queue.popleft()
            self.seen.discard(oldest)
        self.queue.append(fingerprint)
        self.seen.add(fingerprint)



class ChatMonitorWorker(QObject):
    """Low-impact incremental EVE chatlog monitor.

    Older versions rediscovered hundreds of files every ~5 seconds and parsed
    the complete active log after each appended line. This worker keeps a byte
    cursor per channel, reads only appended bytes and only rescans the directory
    when its metadata changes (plus a slow safety fallback).
    """

    alert_found = Signal(str, object, object)
    message_found = Signal(str, object)  # compatibility/generic diagnostics
    intel_message_found = Signal(str, object)
    market_message_found = Signal(str, object)
    status = Signal(str)
    finished = Signal()
    failed = Signal(str)

    # New EVE session logs must be noticed quickly. The frequent check only
    # scans filenames; bounded header parsing happens only for newly-created
    # files. A small targeted recovery scan remains as a rare fallback.
    DIRECTORY_CHECK_SECONDS = 0.5
    DIRECTORY_FORCE_DISCOVERY_SECONDS = 600.0
    SLOW_POLL_MS = 120.0
    SLOW_DISCOVERY_MS = 150.0

    def __init__(
        self,
        channel_paths: dict[str, Path],
        chatlogs_dir: Path | None,
        matcher: AlertMatcher,
        interval_ms: int = 100,
        market_channels: set[str] | None = None,
        intel_channels: set[str] | None = None,
    ) -> None:
        super().__init__()
        self.channel_paths = dict(channel_paths)
        self.chatlogs_dir = Path(chatlogs_dir) if chatlogs_dir else None
        self.matcher = matcher
        self.interval_ms = interval_ms
        self.market_channels = set(channel_paths) if market_channels is None else set(market_channels)
        self.intel_channels = set() if intel_channels is None else set(intel_channels)
        self.monitor_states: dict[str, WorkerMonitorState] = {}
        self.running = False
        self.timer: QTimer | None = None
        self.started_at = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
        self._last_directory_check = 0.0
        self._last_discovery = 0.0
        self._directory_signature: tuple[int, int] | None = None
        self._known_log_files: set[str] = set()
        self._pending_log_files: dict[str, float] = {}

    def _directory_state(self) -> tuple[int, int] | None:
        if self.chatlogs_dir is None:
            return None
        try:
            stat = self.chatlogs_dir.stat()
            return stat.st_mtime_ns, stat.st_ctime_ns
        except OSError:
            return None

    def initialize_monitor_state(self, channel: str) -> bool:
        path = self.channel_paths.get(channel)
        if path is None or not path.exists():
            return False
        try:
            stat = path.stat()
        except OSError:
            return False
        # Start at EOF: only lines written after monitoring starts are eligible.
        self.monitor_states[channel] = WorkerMonitorState(
            path=path,
            offset=stat.st_size,
            mtime_ns=stat.st_mtime_ns,
        )
        return True

    def _chatlog_file_names(self) -> set[str]:
        if self.chatlogs_dir is None:
            return set()
        names: set[str] = set()
        try:
            with os.scandir(self.chatlogs_dir) as entries:
                for entry in entries:
                    if entry.is_file(follow_symlinks=False) and entry.name.casefold().endswith(".txt"):
                        names.add(entry.name)
        except OSError:
            return set()
        return names

    def _adopt_new_session_files(self, new_names: set[str]) -> set[str]:
        """Resolve new chatlogs and return names that matched monitored channels."""
        if self.chatlogs_dir is None or not new_names:
            return set()
        matched_names: set[str] = set()
        candidates: list[tuple[int, Path]] = []
        for name in new_names:
            path = self.chatlogs_dir / name
            try:
                candidates.append((path.stat().st_mtime_ns, path))
            except OSError:
                continue
        for _mtime, path in sorted(candidates, reverse=True):
            try:
                channel = channel_name_from_file(path)
            except OSError:
                continue
            if channel not in self.monitor_states:
                continue
            current = self.channel_paths.get(channel)
            if current != path:
                self.channel_paths[channel] = path
            matched_names.add(path.name)
        return matched_names

    def _rediscover_if_needed(self, now: float) -> None:
        if self.chatlogs_dir is None:
            return
        if now - self._last_directory_check < self.DIRECTORY_CHECK_SECONDS:
            return
        self._last_directory_check = now

        # Fast path: scandir names only. A newly created EVE session file is
        # parsed immediately instead of waiting up to a minute for a full
        # channel discovery pass. Normal appends do not create new filenames.
        names = self._chatlog_file_names()
        if names:
            new_names = names - self._known_log_files
            self._known_log_files = names
            for name in new_names:
                self._pending_log_files.setdefault(name, now)
            if self._pending_log_files:
                matched = self._adopt_new_session_files(set(self._pending_log_files))
                for name in matched:
                    self._pending_log_files.pop(name, None)
                # A just-created EVE log can exist before its header is fully
                # written. Retry unmatched new files briefly instead of losing
                # that session until the ten-minute recovery scan.
                for name, first_seen in tuple(self._pending_log_files.items()):
                    if now - first_seen >= 5.0 or name not in names:
                        self._pending_log_files.pop(name, None)

        # Rare bounded recovery only. This runs in the monitor thread, never the
        # GUI thread, and scans fewer recent files than the main discovery UI.
        if now - self._last_discovery < self.DIRECTORY_FORCE_DISCOVERY_SECONDS:
            return
        started = time.perf_counter()
        discovered = discover_channels(self.chatlogs_dir, max_files=120)
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        self._last_discovery = now
        self._directory_signature = self._directory_state()
        if elapsed_ms >= self.SLOW_DISCOVERY_MS:
            PERFORMANCE_LOGGER.warning(
                "Chatlog targeted recovery took %.1f ms for %d channels",
                elapsed_ms, len(discovered),
            )
        for channel in list(self.monitor_states):
            new_path = discovered.get(channel)
            if new_path is not None:
                self.channel_paths[channel] = new_path

    @Slot()
    def start(self) -> None:
        if self.running:
            return
        self.running = True
        self.monitor_states.clear()
        for channel in self.channel_paths:
            self.initialize_monitor_state(channel)
        now = time.monotonic()
        self._last_directory_check = now
        self._last_discovery = now
        self._directory_signature = self._directory_state()
        self._known_log_files = self._chatlog_file_names()
        self.timer = QTimer(self)
        self.timer.setInterval(self.interval_ms)
        self.timer.timeout.connect(self.poll)
        self.timer.start()

    @Slot()
    def stop(self) -> None:
        self.running = False
        if self.timer is not None:
            self.timer.stop()
            self.timer.deleteLater()
            self.timer = None
        self.monitor_states.clear()
        self.finished.emit()

    def _process_message(self, channel: str, state: WorkerMonitorState, message: ChatMessage) -> None:
        if message.fingerprint in state.seen:
            return
        state.remember(message.fingerprint)
        if message.timestamp < self.started_at or is_channel_motd(message):
            return
        # Intel and market replies are independent consumers. Route them at the
        # worker boundary so GUI processing never needs to query selection
        # widgets for every line and one pipeline cannot delay the other.
        self.message_found.emit(channel, message)
        if channel in self.intel_channels:
            self.intel_message_found.emit(channel, message)
        if channel not in self.market_channels:
            return
        self.market_message_found.emit(channel, message)
        if is_ignored_market_message(message):
            return
        result = self.matcher.evaluate(message.text)
        if result.matched or bool(getattr(result, "detected", False)):
            self.alert_found.emit(channel, message, result)

    @Slot()
    def poll(self) -> None:
        if not self.running:
            return
        poll_started = time.perf_counter()
        try:
            now = time.monotonic()
            self._rediscover_if_needed(now)

            for channel, state in list(self.monitor_states.items()):
                path = self.channel_paths.get(channel, state.path)
                if path is None or not path.exists():
                    continue
                try:
                    stat = path.stat()
                except OSError:
                    continue

                path_changed = state.path != path
                if not path_changed and stat.st_mtime_ns <= state.mtime_ns and stat.st_size == state.offset:
                    continue

                if path_changed:
                    # A freshly created session file is normally small. Read it
                    # once and rely on started_at/fingerprints to avoid old data.
                    state.path = path
                    state.offset = 0
                    state.encoding = ""
                    state.remainder = ""

                tail = read_chat_log_tail(
                    path,
                    state.offset,
                    encoding=state.encoding,
                    remainder=state.remainder,
                )
                state.offset = tail.offset
                state.encoding = tail.encoding
                state.remainder = tail.remainder
                state.mtime_ns = stat.st_mtime_ns
                for message in tail.messages:
                    self._process_message(channel, state, message)
        except Exception as exc:  # noqa: BLE001 - worker safety boundary
            LOGGER.exception("Chat monitor failed")
            self.failed.emit(str(exc))
            self.stop()
            return
        finally:
            elapsed_ms = (time.perf_counter() - poll_started) * 1000.0
            if elapsed_ms >= self.SLOW_POLL_MS:
                PERFORMANCE_LOGGER.warning(
                    "Chatlog poll took %.1f ms for %d monitored channels",
                    elapsed_ms,
                    len(self.monitor_states),
                )
