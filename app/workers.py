from __future__ import annotations

import logging
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QObject, QThread, QTimer, Signal, Slot

from .chatlogs import (
    ChatMessage,
    discover_channels,
    is_channel_motd,
    is_ignored_market_message,
    read_chat_log_tail,
)
from .matcher import AlertMatcher, MatchResult
from .universe import download_and_build_universe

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


class UniverseUpdateWorker(QObject):
    progress = Signal(int, str)
    finished = Signal(dict)
    failed = Signal(str)

    def __init__(self, target_path: Path, language: str = "en") -> None:
        super().__init__()
        self.target_path = target_path
        self.language = language

    @Slot()
    def run(self) -> None:
        try:
            payload = download_and_build_universe(
                self.target_path,
                progress=lambda value, text: self.progress.emit(value, text),
                language=self.language,
                cancelled=lambda: QThread.currentThread().isInterruptionRequested(),
            )
            self.finished.emit(payload)
        except Exception as exc:  # noqa: BLE001 - user-facing worker boundary
            self.failed.emit(str(exc))
        finally:
            # The QObject has worker-thread affinity. Queue its destruction while
            # that thread still owns an event dispatcher; deleting it only after
            # QThread.finished can make Qt destroy timers/QObjects from the GUI
            # thread and, on Windows/PySide, can end in SIGABRT.
            self.deleteLater()


class FunctionWorker(QObject):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, function: Callable[[], object]) -> None:
        super().__init__()
        self.function = function

    @Slot()
    def run(self) -> None:
        try:
            self.finished.emit(self.function())
        except Exception as exc:  # noqa: BLE001 - user-facing worker boundary
            self.failed.emit(str(exc))
        finally:
            # deleteLater must be posted from the worker thread before its event
            # loop is stopped. MainWindow keeps the Python reference alive until
            # QThread.finished, so only the C++ QObject lifetime is finalized here.
            self.deleteLater()


class ChatMonitorWorker(QObject):
    """Low-impact incremental EVE chatlog monitor.

    Older versions rediscovered hundreds of files every ~5 seconds and parsed
    the complete active log after each appended line. This worker keeps a byte
    cursor per channel, reads only appended bytes and only rescans the directory
    when its metadata changes (plus a slow safety fallback).
    """

    alert_found = Signal(str, object, object)
    message_found = Signal(str, object)
    status = Signal(str)
    finished = Signal()
    failed = Signal(str)

    DIRECTORY_CHECK_SECONDS = 60.0
    DIRECTORY_FORCE_DISCOVERY_SECONDS = 600.0
    SLOW_POLL_MS = 120.0
    SLOW_DISCOVERY_MS = 150.0

    def __init__(
        self,
        channel_paths: dict[str, Path],
        chatlogs_dir: Path | None,
        matcher: AlertMatcher,
        interval_ms: int = 750,
        market_channels: set[str] | None = None,
    ) -> None:
        super().__init__()
        self.channel_paths = dict(channel_paths)
        self.chatlogs_dir = Path(chatlogs_dir) if chatlogs_dir else None
        self.matcher = matcher
        self.interval_ms = interval_ms
        self.market_channels = set(channel_paths) if market_channels is None else set(market_channels)
        self.monitor_states: dict[str, WorkerMonitorState] = {}
        self.running = False
        self.timer: QTimer | None = None
        self.started_at = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
        self._last_directory_check = 0.0
        self._last_discovery = 0.0
        self._directory_signature: tuple[int, int] | None = None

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

    def _rediscover_if_needed(self, now: float) -> None:
        if self.chatlogs_dir is None:
            return
        if now - self._last_directory_check < self.DIRECTORY_CHECK_SECONDS:
            return
        self._last_directory_check = now
        signature = self._directory_state()
        force = now - self._last_discovery >= self.DIRECTORY_FORCE_DISCOVERY_SECONDS
        if not force and signature == self._directory_signature:
            return
        if not force:
            # EVE updates the directory metadata while appending normal chat
            # lines. A changed directory timestamp alone must not trigger an
            # expensive full discovery. Rescan only while all known monitored
            # files are idle/missing, which is when a new session file may have
            # replaced one of them.
            monitored_file_changed = False
            for state in self.monitor_states.values():
                try:
                    stat = state.path.stat()
                except OSError:
                    continue
                if stat.st_mtime_ns > state.mtime_ns or stat.st_size != state.offset:
                    monitored_file_changed = True
                    break
            if monitored_file_changed:
                self._directory_signature = signature
                return

        started = time.perf_counter()
        discovered = discover_channels(self.chatlogs_dir)
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        self._last_discovery = now
        self._directory_signature = signature
        if elapsed_ms >= self.SLOW_DISCOVERY_MS:
            PERFORMANCE_LOGGER.warning(
                "Chatlog discovery took %.1f ms for %d channels",
                elapsed_ms,
                len(discovered),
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
        # Every selected chat reaches the independent intel flow.
        self.message_found.emit(channel, message)
        if channel not in self.market_channels or is_ignored_market_message(message):
            return
        result = self.matcher.evaluate(message.text)
        if result.matched:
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
