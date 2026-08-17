from __future__ import annotations

from collections.abc import Iterable


def foreground_context_allowed(
    foreground_pid: int,
    pearl_pid: int,
    eve_pids: Iterable[int],
    *,
    foreground_minimized: bool = False,
) -> bool:
    """Strict visibility rule for the Preview Tool EVE/PEARL mode.

    Only the process that owns the current foreground root window matters.
    Open or previously active EVE clients do not keep previews visible while an
    unrelated application owns the foreground.
    """
    pid = int(foreground_pid or 0)
    if foreground_minimized or pid <= 0:
        return False
    if pid == int(pearl_pid or 0):
        return True
    allowed_eve_pids = {int(value) for value in eve_pids if int(value) > 0}
    return pid in allowed_eve_pids


def hotkey_foreground_context_allowed(
    foreground_root: int,
    foreground_pid: int,
    pearl_pid: int,
    eve_roots: Iterable[int],
    eve_pids: Iterable[int],
    custom_roots: Iterable[int] = (),
    *,
    foreground_minimized: bool = False,
) -> bool:
    """Return whether a global Preview hotkey may fire in the current context.

    Managed root HWNDs are authoritative for EVE/custom preview sources. PID is
    kept as a compatibility fallback, because foreground process lookup can
    differ after direct mouse activation in some Windows/EVE client states.
    """
    root = int(foreground_root or 0)
    pid = int(foreground_pid or 0)
    if foreground_minimized or root <= 0:
        return False
    managed_roots = {int(value) for value in eve_roots if int(value) > 0}
    managed_roots.update(int(value) for value in custom_roots if int(value) > 0)
    if root in managed_roots:
        return True
    if pid == int(pearl_pid or 0) and pid > 0:
        return True
    allowed_eve_pids = {int(value) for value in eve_pids if int(value) > 0}
    return pid in allowed_eve_pids


def previous_managed_window(
    current_hwnd: int,
    target_hwnd: int,
    managed_hwnds: Iterable[int],
) -> int:
    """Return a valid previous managed source without learning external windows."""
    current = int(current_hwnd or 0)
    target = int(target_hwnd or 0)
    managed = {int(value) for value in managed_hwnds if int(value) > 0}
    if current > 0 and current != target and current in managed:
        return current
    return 0


def inactive_eve_windows(
    target_hwnd: int,
    eve_hwnds: Iterable[int],
    *,
    enabled: bool,
) -> tuple[int, ...]:
    """Return only inactive EVE windows; unrelated desktop apps are never touched."""
    if not enabled:
        return ()
    target = int(target_hwnd or 0)
    return tuple(
        hwnd
        for hwnd in dict.fromkeys(int(value) for value in eve_hwnds if int(value) > 0)
        if hwnd != target
    )

