from __future__ import annotations

from functools import lru_cache

from ..app_paths import resource_path


@lru_cache(maxsize=1)
def ice_systems() -> frozenset[str]:
    """Systems flagged by SMT as having an ice field/anomaly."""
    path = resource_path("data", "iceSystems.csv")
    try:
        return frozenset(
            line.strip().upper()
            for line in path.read_text(encoding="utf-8-sig").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        )
    except OSError:
        return frozenset()


@lru_cache(maxsize=1)
def jove_observatory_systems() -> frozenset[str]:
    """Systems with Jove Observatories, which can spawn Unidentified Wormholes."""
    path = resource_path("data", "JoveSystems.csv")
    try:
        rows = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return frozenset()
    names: set[str] = set()
    for index, line in enumerate(rows):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if index == 0 and line.casefold().startswith("system;"):
            continue
        name = line.split(";", 1)[0].strip().upper()
        if name:
            names.add(name)
    return frozenset(names)
