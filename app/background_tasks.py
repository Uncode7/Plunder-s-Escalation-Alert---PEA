from __future__ import annotations

import logging
import queue
import threading
import time
import traceback
from collections import OrderedDict
from dataclasses import dataclass
from typing import Callable

LOGGER = logging.getLogger(__name__)


@dataclass
class _Task:
    token: int
    key: str
    group: str
    function: Callable[[], object]
    on_success: Callable[[object], None] | None
    on_error: Callable[[str], None] | None
    on_done: Callable[[], None] | None
    thread: threading.Thread | None = None
    cancelled: bool = False


class BackgroundTaskHub:
    """Run short blocking jobs without giving Qt objects worker-thread affinity.

    Jobs execute in daemon ``threading.Thread`` instances. The worker threads
    never touch widgets, QTimers, QObjects or QThreads. Results are placed in a
    standard-library queue and must be drained by the GUI thread, normally from
    one QTimer owned by MainWindow.

    A named group can serialize incompatible jobs. PEARL uses this for ESI
    structure discovery so Ansiblex and Pharolux scans cannot race each other.
    """

    def __init__(
        self,
        marker: Callable[..., None] | None = None,
    ) -> None:
        self._marker = marker
        self._completed: queue.SimpleQueue[tuple[str, object]] = queue.SimpleQueue()
        self._active: dict[str, _Task] = {}
        self._active_groups: dict[str, str] = {}
        self._pending_groups: dict[str, OrderedDict[str, _Task]] = {}
        self._queued_keys: set[str] = set()
        self._token = 0
        self._closed = False

    def is_active(self, key: str, *, include_queued: bool = True) -> bool:
        return key in self._active or (include_queued and key in self._queued_keys)

    def active_keys(self) -> tuple[str, ...]:
        return tuple(self._active)

    def queued_keys(self) -> tuple[str, ...]:
        return tuple(sorted(self._queued_keys))

    def _mark(self, name: str, **values: object) -> None:
        if self._marker is None:
            return
        try:
            self._marker(name, **values)
        except Exception:
            pass

    def start(
        self,
        key: str,
        function: Callable[[], object],
        *,
        on_success: Callable[[object], None] | None = None,
        on_error: Callable[[str], None] | None = None,
        on_done: Callable[[], None] | None = None,
        group: str = "",
        queue_if_group_busy: bool = False,
    ) -> bool:
        if self._closed or self.is_active(key):
            return False
        self._token += 1
        task = _Task(
            token=self._token,
            key=str(key),
            group=str(group or ""),
            function=function,
            on_success=on_success,
            on_error=on_error,
            on_done=on_done,
        )
        if task.group and task.group in self._active_groups:
            if not queue_if_group_busy:
                return False
            pending = self._pending_groups.setdefault(task.group, OrderedDict())
            pending[task.key] = task
            self._queued_keys.add(task.key)
            self._mark("background_task_queued", key=task.key, group=task.group)
            return True
        self._launch(task)
        return True

    def _launch(self, task: _Task) -> None:
        if self._closed:
            return
        self._queued_keys.discard(task.key)
        self._active[task.key] = task
        if task.group:
            self._active_groups[task.group] = task.key
        self._mark("background_task_start", key=task.key, group=task.group)
        thread = threading.Thread(
            target=self._execute,
            args=(task,),
            name=f"PEARL-{task.key}",
            daemon=True,
        )
        task.thread = thread
        thread.start()

    def _execute(self, task: _Task) -> None:
        try:
            result = task.function()
        except Exception as exc:  # noqa: BLE001 - background boundary
            self._completed.put(("error", (task, str(exc), traceback.format_exc())))
        else:
            self._completed.put(("success", (task, result)))

    def post(self, callback: Callable[..., None], *args: object, **kwargs: object) -> None:
        """Schedule a plain callback to be executed by the GUI drain loop."""
        if not self._closed:
            self._completed.put(("callback", (callback, args, kwargs)))

    def drain(self, maximum: int = 128, time_budget_ms: float | None = None) -> int:
        """Deliver completions without monopolizing the GUI event loop.

        A budget limits *batches* of ready callbacks; individual callbacks are
        also timed so the next diagnostics log identifies the offending task.
        """
        delivered = 0
        drain_started = time.perf_counter()
        budget_s = None if time_budget_ms is None else max(0.0, float(time_budget_ms)) / 1000.0
        while delivered < max(1, int(maximum)):
            if delivered and budget_s is not None and time.perf_counter() - drain_started >= budget_s:
                break
            try:
                kind, payload = self._completed.get_nowait()
            except queue.Empty:
                break
            delivered += 1
            if kind == "callback":
                if self._closed:
                    continue
                callback, args, kwargs = payload  # type: ignore[misc]
                callback_started = time.perf_counter()
                try:
                    callback(*args, **kwargs)
                except Exception:  # noqa: BLE001
                    LOGGER.exception("Background GUI callback failed")
                finally:
                    callback_ms = (time.perf_counter() - callback_started) * 1000.0
                    if callback_ms >= 75.0:
                        LOGGER.warning("Background GUI callback took %.1f ms: %r", callback_ms, callback)
                continue

            if kind == "success":
                task, result = payload  # type: ignore[misc]
                error = ""
                trace = ""
            else:
                task, error, trace = payload  # type: ignore[misc]
                result = None

            current = self._active.get(task.key)
            if current is None or current.token != task.token:
                continue
            self._active.pop(task.key, None)
            if task.group and self._active_groups.get(task.group) == task.key:
                self._active_groups.pop(task.group, None)

            self._mark(
                "background_task_done",
                key=task.key,
                group=task.group,
                status="success" if kind == "success" else "error",
            )

            if not self._closed and not task.cancelled:
                completion_started = time.perf_counter()
                try:
                    if kind == "success":
                        if task.on_success is not None:
                            task.on_success(result)
                    else:
                        LOGGER.error(
                            "Background task %s failed: %s\n%s",
                            task.key,
                            error,
                            trace,
                        )
                        if task.on_error is not None:
                            task.on_error(str(error))
                except Exception:  # noqa: BLE001
                    LOGGER.exception("Background task completion callback failed: %s", task.key)
                finally:
                    if task.on_done is not None:
                        try:
                            task.on_done()
                        except Exception:  # noqa: BLE001
                            LOGGER.exception("Background task finalizer failed: %s", task.key)
                    completion_ms = (time.perf_counter() - completion_started) * 1000.0
                    if completion_ms >= 75.0:
                        LOGGER.warning(
                            "Background completion callback took %.1f ms: key=%s group=%s",
                            completion_ms, task.key, task.group,
                        )

            if task.group and not self._closed and task.group not in self._active_groups:
                pending = self._pending_groups.get(task.group)
                if pending:
                    _next_key, next_task = pending.popitem(last=False)
                    self._queued_keys.discard(next_task.key)
                    if not pending:
                        self._pending_groups.pop(task.group, None)
                    self._launch(next_task)
        return delivered

    def cancel(self, key: str) -> None:
        task = self._active.get(key)
        if task is not None:
            task.cancelled = True
            task.on_success = None
            task.on_error = None
            task.on_done = None
        for group, pending in list(self._pending_groups.items()):
            queued = pending.pop(key, None)
            if queued is not None:
                queued.cancelled = True
                self._queued_keys.discard(key)
            if not pending:
                self._pending_groups.pop(group, None)

    def close(self) -> None:
        """Detach UI callbacks and let in-flight daemon threads finish harmlessly."""
        self._closed = True
        for task in self._active.values():
            task.cancelled = True
            task.on_success = None
            task.on_error = None
            task.on_done = None
        self._pending_groups.clear()
        self._queued_keys.clear()
