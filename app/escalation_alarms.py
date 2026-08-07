from __future__ import annotations

from datetime import datetime
from typing import Iterable, Mapping


INACTIVE_STATUSES = {"completed", "failed", "removed", "expired"}


def due_escalation_alarm(
    entries: Iterable[Mapping[str, object]],
    notified: Mapping[str, object],
    *,
    now: datetime,
    warning_minutes: int = 60,
    urgent_minutes: int = 30,
) -> tuple[str, str, int] | None:
    """Return the most urgent pending threshold as (id, level, seconds).

    Only one alarm is returned per check so a newly imported escalation with
    less than the urgent threshold does not play both sounds back-to-back.
    """

    warning_seconds = max(1, int(warning_minutes)) * 60
    urgent_seconds = max(1, min(int(urgent_minutes), int(warning_minutes))) * 60
    due: list[tuple[int, str, str]] = []
    for entry in entries:
        status = str(entry.get("status", "purchased") or "purchased").casefold()
        if status in INACTIVE_STATUSES:
            continue
        identifier = str(entry.get("id", "") or "").strip()
        expires_at = str(entry.get("expires_at", "") or "").strip()
        if not identifier or not expires_at:
            continue
        try:
            expiration = datetime.fromisoformat(expires_at)
        except ValueError:
            continue
        seconds = int((expiration - now).total_seconds())
        if seconds <= 0:
            continue
        state = notified.get(identifier, {})
        levels = set(state) if isinstance(state, (list, tuple, set)) else {
            key for key, value in dict(state).items() if value
        } if isinstance(state, dict) else set()
        if seconds <= urgent_seconds and "urgent" not in levels:
            due.append((seconds, identifier, "urgent"))
        elif seconds <= warning_seconds and "warning" not in levels:
            due.append((seconds, identifier, "warning"))
    if not due:
        return None
    due.sort(key=lambda item: item[0])
    seconds, identifier, level = due[0]
    return identifier, level, seconds
