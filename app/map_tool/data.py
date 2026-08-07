from __future__ import annotations

import hashlib
import json
import math
from collections import deque
from pathlib import Path
from typing import Iterable

from ..app_paths import resource_path


class MapDataRepository:
    """Read and query the compact SMT-derived map dataset bundled with PEARL."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or resource_path("data", "pearl_map_data.json")
        self.metadata: dict[str, object] = {}
        self.regions: dict[str, dict[str, object]] = {}
        self.systems: dict[str, dict[str, object]] = {}
        self._region_lookup: dict[str, str] = {}
        self._jump_cache: dict[tuple[str, int], dict[str, int]] = {}
        self._expanded_layout_cache: dict[tuple[str, int, tuple[str, ...]], dict[str, dict[str, object]]] = {}
        self.load()

    def load(self) -> None:
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            payload = {}
        self.metadata = dict(payload.get("metadata", {})) if isinstance(payload, dict) else {}
        raw_regions = payload.get("regions", {}) if isinstance(payload, dict) else {}
        raw_systems = payload.get("systems", {}) if isinstance(payload, dict) else {}
        self.regions = {
            str(name): dict(value)
            for name, value in raw_regions.items()
            if isinstance(name, str) and isinstance(value, dict)
        } if isinstance(raw_regions, dict) else {}
        self.systems = {
            str(name).upper(): dict(value)
            for name, value in raw_systems.items()
            if isinstance(name, str) and isinstance(value, dict)
        } if isinstance(raw_systems, dict) else {}
        self._region_lookup = {name.casefold(): name for name in self.regions}
        self._jump_cache.clear()
        self._expanded_layout_cache.clear()

    @property
    def ready(self) -> bool:
        return bool(self.regions and self.systems)

    def region_names(self, include_meta: bool = False) -> list[str]:
        names = []
        for name, details in self.regions.items():
            if not include_meta and bool(details.get("meta", False)):
                continue
            names.append(name)
        return sorted(names, key=str.casefold)

    def canonical_region(self, value: str) -> str:
        return self._region_lookup.get(value.strip().casefold(), "")

    def system(self, name: str) -> dict[str, object]:
        return self.systems.get(name.strip().upper(), {})

    def system_region(self, name: str) -> str:
        return str(self.system(name).get("region", ""))

    def region_systems(self, region: str) -> dict[str, dict[str, object]]:
        canonical = self.canonical_region(region)
        details = self.regions.get(canonical, {})
        value = details.get("systems", {}) if isinstance(details, dict) else {}
        return {
            str(name).upper(): dict(item)
            for name, item in value.items()
            if isinstance(name, str) and isinstance(item, dict)
        } if isinstance(value, dict) else {}

    def neighbors(self, system: str) -> tuple[str, ...]:
        raw = self.system(system).get("jumps", [])
        if not isinstance(raw, list):
            return ()
        return tuple(str(item).upper() for item in raw if str(item).strip())

    def systems_within_jumps(self, origin: str, maximum_jumps: int) -> dict[str, int]:
        start = origin.strip().upper()
        maximum = max(0, min(20, int(maximum_jumps)))
        key = (start, maximum)
        cached = self._jump_cache.get(key)
        if cached is not None:
            return dict(cached)
        if start not in self.systems:
            return {}
        found = {start: 0}
        queue: deque[str] = deque([start])
        while queue:
            current = queue.popleft()
            distance = found[current]
            if distance >= maximum:
                continue
            for neighbor in self.neighbors(current):
                if neighbor in found:
                    continue
                found[neighbor] = distance + 1
                queue.append(neighbor)
        self._jump_cache[key] = dict(found)
        return found

    def combined_danger_coverage(
        self,
        origins: Iterable[tuple[str, str]],
        maximum_jumps: int,
    ) -> tuple[dict[str, int], dict[str, tuple[str, ...]]]:
        """Return nearest distance and character ownership for combined danger zones."""
        distances: dict[str, int] = {}
        owners: dict[str, list[str]] = {}
        for owner, origin in origins:
            for system, distance in self.systems_within_jumps(origin, maximum_jumps).items():
                if system not in distances or distance < distances[system]:
                    distances[system] = distance
                owners.setdefault(system, []).append(owner)
        return distances, {
            system: tuple(dict.fromkeys(names)) for system, names in owners.items()
        }

    def relevant_danger_systems_for_region(
        self,
        region: str,
        origins: Iterable[tuple[str, str]],
        danger_owners: dict[str, tuple[str, ...]],
    ) -> set[str]:
        """Limit automatic map expansion to danger zones based in this region.

        Danger markers belonging to characters in other regions remain visible
        when they overlap the selected region's existing edge layout, but they
        no longer pull whole unrelated regional clusters into the focused map.
        """
        canonical = self.canonical_region(region)
        if not canonical:
            return set()
        regional_owners = {
            str(owner)
            for owner, origin in origins
            if self.system_region(origin) == canonical
        }
        visible_layout = set(self.region_systems(canonical))
        return {
            str(system).strip().upper()
            for system, owners in danger_owners.items()
            if str(system).strip()
            and (
                str(system).strip().upper() in visible_layout
                or any(str(owner) in regional_owners for owner in owners)
            )
        }

    def systems_within_light_years(self, origin: str, maximum_ly: float) -> set[str]:
        start = self.system(origin)
        position = start.get("position") if isinstance(start, dict) else None
        if not isinstance(position, list) or len(position) != 3:
            return set()
        try:
            start_pos = tuple(float(value) for value in position)
            maximum_m = float(maximum_ly) * 9_460_000_000_000_000.0
            maximum_sq = maximum_m * maximum_m
        except (TypeError, ValueError):
            return set()
        result: set[str] = set()
        for name, details in self.systems.items():
            candidate = details.get("position")
            if not isinstance(candidate, list) or len(candidate) != 3:
                continue
            try:
                delta = sum((float(candidate[index]) - start_pos[index]) ** 2 for index in range(3))
            except (TypeError, ValueError):
                continue
            if delta <= maximum_sq:
                result.add(name)
        return result

    @staticmethod
    def _stable_angle(name: str, attempt: int = 0) -> float:
        digest = hashlib.blake2b(f"{name}:{attempt}".encode("utf-8"), digest_size=8).digest()
        value = int.from_bytes(digest, "big") / float(2**64)
        return value * math.tau

    @staticmethod
    def _position_is_free(
        layouts: dict[str, dict[str, object]],
        x: float,
        y: float,
        minimum_distance: float = 30.0,
    ) -> bool:
        minimum_sq = minimum_distance * minimum_distance
        for details in layouts.values():
            try:
                dx = float(details.get("x", 0.0)) - x
                dy = float(details.get("y", 0.0)) - y
            except (TypeError, ValueError):
                continue
            if dx * dx + dy * dy < minimum_sq:
                return False
        return True

    def _place_external_system(
        self,
        layouts: dict[str, dict[str, object]],
        system: str,
        parent: str | None,
        depth: int,
    ) -> dict[str, object]:
        if parent and parent in layouts:
            base = layouts[parent]
            base_x = float(base.get("x", 0.0))
            base_y = float(base.get("y", 0.0))
        elif layouts:
            xs = [float(item.get("x", 0.0)) for item in layouts.values()]
            ys = [float(item.get("y", 0.0)) for item in layouts.values()]
            base_x = sum(xs) / len(xs)
            base_y = sum(ys) / len(ys)
        else:
            base_x = base_y = 0.0
        radius = 52.0 + max(0, depth - 1) * 16.0
        for attempt in range(24):
            angle = self._stable_angle(system, attempt)
            x = base_x + math.cos(angle) * radius
            y = base_y + math.sin(angle) * radius
            if self._position_is_free(layouts, x, y):
                break
            radius += 8.0
        return {
            "x": x,
            "y": y,
            "out": True,
            "region": self.system_region(system),
            "text": "Auto",
            "generated": True,
            "external_depth": max(1, depth),
        }

    def expanded_region_systems(
        self,
        region: str,
        external_depth: int = 0,
        include_systems: Iterable[str] = (),
    ) -> dict[str, dict[str, object]]:
        """Return a regional layout with optional neighboring/danger systems.

        SMT layouts already contain a handful of edge systems. Missing systems are
        placed deterministically near the closest visible connection, which keeps
        the original layout intact while allowing exact danger coverage across a
        regional border.
        """
        canonical = self.canonical_region(region)
        depth_limit = max(0, min(6, int(external_depth)))
        requested = tuple(sorted({str(value).strip().upper() for value in include_systems if str(value).strip()}))
        cache_key = (canonical, depth_limit, requested)
        cached = self._expanded_layout_cache.get(cache_key)
        if cached is not None:
            return {name: dict(details) for name, details in cached.items()}

        layouts = self.region_systems(canonical)
        if not layouts:
            return {}
        main_systems = {
            name for name, details in layouts.items()
            if not bool(details.get("out", False))
        }
        visible = set(layouts)
        parent: dict[str, str | None] = {name: None for name in visible}
        distance: dict[str, int] = {name: 0 for name in visible}
        queue: deque[str] = deque(visible)
        while queue:
            current = queue.popleft()
            current_distance = distance[current]
            if current_distance >= max(depth_limit, 8):
                continue
            for neighbor in self.neighbors(current):
                if neighbor in distance:
                    continue
                distance[neighbor] = current_distance + 1
                parent[neighbor] = current
                queue.append(neighbor)

        additions: set[str] = set()
        if depth_limit:
            for system, dist in distance.items():
                if dist <= depth_limit and self.system_region(system) != canonical:
                    additions.add(system)
        for target in requested:
            if target not in self.systems or target in visible:
                continue
            # Add the target and its shortest known chain back to the existing map.
            current = target
            chain: list[str] = []
            seen: set[str] = set()
            while current not in visible and current in parent and current not in seen:
                seen.add(current)
                chain.append(current)
                next_value = parent.get(current)
                if next_value is None:
                    break
                current = next_value
            if current in visible:
                additions.update(chain)

        ordered = sorted(additions, key=lambda value: (distance.get(value, 999), value))
        for system in ordered:
            if system in layouts:
                continue
            candidate_parent = parent.get(system)
            while candidate_parent and candidate_parent not in layouts:
                candidate_parent = parent.get(candidate_parent)
            layouts[system] = self._place_external_system(
                layouts,
                system,
                candidate_parent,
                distance.get(system, 1),
            )

        # Preserve a clear marker for systems that truly belong to the selected map.
        for name, details in layouts.items():
            details.setdefault("region", self.system_region(name))
            if name in main_systems:
                details["out"] = False
        self._expanded_layout_cache[cache_key] = {
            name: dict(details) for name, details in layouts.items()
        }
        return layouts

    def fallback_universe_payload(self) -> dict[str, object]:
        systems = {
            name: str(details.get("region", ""))
            for name, details in self.systems.items()
            if str(details.get("region", ""))
        }
        system_details = {
            name: {
                "id": int(details.get("id", 0) or 0),
                "region": str(details.get("region", "")),
                "position": list(details.get("position", [0.0, 0.0, 0.0])),
                "security": float(details.get("security", 0.0) or 0.0),
            }
            for name, details in self.systems.items()
        }
        stargates = {name: list(self.neighbors(name)) for name in self.systems}
        return {
            "metadata": {
                "source": "Bundled SMT 1.49 fallback data",
                "license": "MIT",
                "system_count": len(systems),
                "region_count": len(set(systems.values())),
                "fallback": True,
            },
            "regions": sorted(set(systems.values()), key=str.casefold),
            "systems": systems,
            "system_details": system_details,
            "stargates": stargates,
        }

    @staticmethod
    def normalize_route(values: Iterable[object]) -> list[str]:
        return [str(value).strip().upper() for value in values if str(value).strip()]
