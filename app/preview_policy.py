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
