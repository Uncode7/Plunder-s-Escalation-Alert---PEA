from __future__ import annotations

import re
from collections.abc import Container


def extract_system_mentions(text: str, known_systems: Container[str]) -> set[str]:
    """Return exact EVE system names mentioned in a chat line.

    Supports common one-, two- and three-token names while avoiding a scan of
    every system for each message. The caller passes an uppercase lookup such
    as UniverseDatabase.system_to_region.
    """
    tokens = re.findall(r"[A-Z0-9'-]+", text.upper())
    found: set[str] = set()
    for size in (3, 2, 1):
        for index in range(0, len(tokens) - size + 1):
            candidate = " ".join(tokens[index:index + size])
            if candidate in known_systems:
                found.add(candidate)
    return found
