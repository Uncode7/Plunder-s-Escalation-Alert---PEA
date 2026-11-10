from __future__ import annotations

import threading
import time
from typing import Callable, Iterable


class PreviewClientWatcher:
    """Low-cost native EVE-window discovery independent from Qt visibility.

    The watcher never touches QWidget/DWM state.  It only observes the current
    EVE HWND signature and asks PreviewManager (through a queued Qt signal) to
    rescan when that signature changes.  This keeps newly opened EVE clients
    discoverable even while the PEARL main window is hidden/minimized to tray.
    """

    def __init__(
        self,
        *,
        enumerate_clients: Callable[[], Iterable[object]],
        on_change: Callable[[], None],
        interval_seconds: float = 1.0,
    ) -> None:
        self._enumerate_clients = enumerate_clients
        self._on_change = on_change
        self._interval_seconds = max(0.25, float(interval_seconds))
        self._stop_event = threading.Event()
        self._signature: tuple[tuple[int, int, str, str], ...] | None = None
        self._thread = threading.Thread(
            target=self._run,
            name="PEARL-PreviewClientWatcher",
            daemon=True,
        )
        self._thread.start()

    @staticmethod
    def _client_signature(clients: Iterable[object]) -> tuple[tuple[int, int, str, str], ...]:
        values: list[tuple[int, int, str, str]] = []
        for client in clients:
            try:
                values.append((
                    int(getattr(client, "hwnd", 0) or 0),
                    int(getattr(client, "pid", 0) or 0),
                    str(getattr(client, "title", "") or ""),
                    str(getattr(client, "character", "") or ""),
                ))
            except (TypeError, ValueError):
                continue
        return tuple(sorted(values))

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread.is_alive():
            self._thread.join(timeout=0.5)

    def _run(self) -> None:
        while not self._stop_event.is_set():
            try:
                signature = self._client_signature(self._enumerate_clients())
                if self._signature is None:
                    self._signature = signature
                elif signature != self._signature:
                    self._signature = signature
                    self._on_change()
            except Exception:
                # A discovery probe is advisory; the existing WinEvent/periodic
                # refresh paths remain authoritative and must not be disrupted.
                pass
            self._stop_event.wait(self._interval_seconds)
