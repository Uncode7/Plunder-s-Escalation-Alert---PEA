from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Mapping


_COUNT_PATTERNS = (
    re.compile(r"\+\s*(\d{2,4})\b", re.IGNORECASE),
    re.compile(r"\b(\d{2,4})\s*\+", re.IGNORECASE),
    re.compile(r"\b(\d{2,4})\s*(?:ish|aprox\.?|aproximadamente|approximately)\b", re.IGNORECASE),
)


@dataclass(frozen=True)
class FleetSpikeMatch:
    system: str
    count: int


def _aliases(system: str) -> tuple[str, ...]:
    name = str(system or "").strip().upper()
    values = [name]
    if "-" in name:
        prefix = name.split("-", 1)[0]
        if len(prefix) >= 3:
            values.append(prefix)
    return tuple(dict.fromkeys(values))


def detect_regional_fleet_spike(
    text: str,
    system_to_region: Mapping[str, str],
    *,
    region: str = "Tenerifis",
    minimum_count: int = 60,
) -> FleetSpikeMatch | None:
    """Detect a new-chat fleet-count callout for a system in one region.

    The trigger deliberately requires an explicit approximation marker such as
    ``+70``, ``70+`` or ``70 ish``. A bare number is ignored so ordinary intel
    timestamps, ship counts and character names do not activate the joke.
    """

    message = str(text or "")
    if not message.strip():
        return None
    count = 0
    for pattern in _COUNT_PATTERNS:
        for match in pattern.finditer(message):
            try:
                count = max(count, int(match.group(1)))
            except (TypeError, ValueError):
                continue
    if count < max(1, int(minimum_count)):
        return None

    wanted_region = str(region or "").strip().casefold()
    upper_message = message.upper()
    candidates: list[tuple[int, str]] = []
    for raw_system, raw_region in system_to_region.items():
        system = str(raw_system or "").strip().upper()
        if not system or str(raw_region or "").strip().casefold() != wanted_region:
            continue
        for alias in _aliases(system):
            if re.search(rf"(?<![A-Z0-9]){re.escape(alias)}(?![A-Z0-9])", upper_message):
                candidates.append((len(alias), system))
                break
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return FleetSpikeMatch(candidates[0][1], count)
