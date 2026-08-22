from __future__ import annotations

from dataclasses import dataclass
import threading
import time
from typing import Callable, Iterable


@dataclass(frozen=True)
class PreviewSwitchRequest:
    hwnd: int
    source: str
    sequence: int
    requested_at: float
    ignored_vks: tuple[int, ...] = ()


@dataclass(frozen=True)
class PreviewSwitchResult:
    hwnd: int
    source: str
    sequence: int
    activated: bool
    foreground_before: int
    foreground_after: int
    wait_ms: float
    activation_ms: float
    active_inputs_at_timeout: tuple[int, ...] = ()
    cancelled: bool = False


class PreviewSwitchRuntime:
    """Native Preview foreground worker independent from the Qt event loop.

    The worker owns only switch arbitration and Win32-safe callbacks supplied by
    PreviewManager.  It never touches QWidget/QPixmap/DWM objects.  Requests are
    latest-wins while physical input is still held, preventing a rapid 1->2->3->4
    sequence from building a delayed backlog.  There is deliberately no settle
    delay: activation happens on the first observed input-neutral sample.
    A Preview-owned main hotkey key may be ignored for that request because its
    lifecycle is owned by RegisterHotKey or the low-level fallback; modifier
    keys and unrelated keyboard/mouse input remain blockers.
    """

    def __init__(
        self,
        *,
        active_inputs: Callable[[], Iterable[int]],
        is_window: Callable[[int], bool],
        foreground_window: Callable[[], int],
        activate_window: Callable[[int, bool, dict[str, object] | None], bool],
        on_result: Callable[[PreviewSwitchResult], None],
        restore_on_activate: Callable[[], bool],
        timeout_seconds: float = 3.0,
        poll_seconds: float = 0.001,
    ) -> None:
        self._active_inputs = active_inputs
        self._is_window = is_window
        self._foreground_window = foreground_window
        self._activate_window = activate_window
        self._on_result = on_result
        self._restore_on_activate = restore_on_activate
        self._timeout_seconds = max(0.1, float(timeout_seconds))
        self._poll_seconds = max(0.0005, float(poll_seconds))
        self._condition = threading.Condition()
        self._latest: PreviewSwitchRequest | None = None
        self._sequence = 0
        self._stopping = False
        self._thread = threading.Thread(
            target=self._run,
            name="PEARL-PreviewSwitch",
            daemon=True,
        )
        self._thread.start()

    def request(
        self,
        hwnd: int,
        source: str,
        *,
        ignored_vks: Iterable[int] = (),
    ) -> int:
        ignored = tuple(sorted({int(vk) for vk in ignored_vks if int(vk) > 0}))
        with self._condition:
            self._sequence += 1
            sequence = self._sequence
            self._latest = PreviewSwitchRequest(
                hwnd=int(hwnd),
                source=str(source or "unknown"),
                sequence=sequence,
                requested_at=time.perf_counter(),
                ignored_vks=ignored,
            )
            self._condition.notify()
            return sequence

    def stop(self) -> None:
        with self._condition:
            self._stopping = True
            self._latest = None
            self._condition.notify_all()
        if self._thread.is_alive():
            self._thread.join(timeout=0.5)

    def _take_latest(self) -> PreviewSwitchRequest | None:
        with self._condition:
            while not self._stopping and self._latest is None:
                self._condition.wait()
            if self._stopping:
                return None
            request = self._latest
            self._latest = None
            return request

    def _replace_if_newer(self, current: PreviewSwitchRequest) -> PreviewSwitchRequest:
        with self._condition:
            pending = self._latest
            if pending is not None and pending.sequence > current.sequence:
                self._latest = None
                return pending
            return current

    def _run(self) -> None:
        while True:
            request = self._take_latest()
            if request is None:
                return
            request = self._wait_until_safe(request)
            if self._stopping:
                return
            if not self._is_window(request.hwnd):
                continue
            active = self._blocking_inputs(request)
            waited_ms = (time.perf_counter() - request.requested_at) * 1000.0
            if active:
                self._on_result(
                    PreviewSwitchResult(
                        hwnd=request.hwnd,
                        source=request.source,
                        sequence=request.sequence,
                        activated=False,
                        foreground_before=int(self._foreground_window() or 0),
                        foreground_after=int(self._foreground_window() or 0),
                        wait_ms=waited_ms,
                        activation_ms=0.0,
                        active_inputs_at_timeout=active,
                        cancelled=True,
                    )
                )
                continue

            before = int(self._foreground_window() or 0)
            diagnostics: dict[str, object] = {"source": request.source}
            started = time.perf_counter()
            activated = bool(
                self._activate_window(
                    request.hwnd,
                    bool(self._restore_on_activate()),
                    diagnostics,
                )
            )
            activation_ms = (time.perf_counter() - started) * 1000.0
            after = int(self._foreground_window() or 0)
            self._on_result(
                PreviewSwitchResult(
                    hwnd=request.hwnd,
                    source=request.source,
                    sequence=request.sequence,
                    activated=activated,
                    foreground_before=before,
                    foreground_after=after,
                    wait_ms=waited_ms,
                    activation_ms=activation_ms,
                )
            )


    def _blocking_inputs(self, request: PreviewSwitchRequest) -> tuple[int, ...]:
        ignored = set(int(vk) for vk in request.ignored_vks)
        return tuple(
            int(vk)
            for vk in self._active_inputs()
            if int(vk) not in ignored
        )

    def _wait_until_safe(self, request: PreviewSwitchRequest) -> PreviewSwitchRequest:
        deadline = request.requested_at + self._timeout_seconds
        current = request
        while not self._stopping:
            current = self._replace_if_newer(current)
            # A newer request gets its own timeout budget and supersedes the old
            # target rather than waiting for stale switches to drain later.
            deadline = max(deadline, current.requested_at + self._timeout_seconds)
            if not self._is_window(current.hwnd):
                return current
            if not self._blocking_inputs(current):
                return current
            if time.perf_counter() >= deadline:
                return current
            # Event/condition wait wakes immediately for a newer target; the
            # short timeout only polls physical key state and is not a cooldown.
            with self._condition:
                if self._latest is None and not self._stopping:
                    self._condition.wait(timeout=self._poll_seconds)
        return current
