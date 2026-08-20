from __future__ import annotations

import heapq
import math
from collections import deque
from dataclasses import dataclass
from typing import Iterable

from .ansiblex import AnsiblexLink, ansiblex_adjacency

EVE_LIGHT_YEAR_METERS = 9_460_000_000_000_000.0
BLACK_OPS_BASE_RANGE_LY = 4.0
# Jump/bridge range must match the client strictly. A previous +0.05 LY
# Pharolux allowance could make PEARL recommend a bridge that EVE rejects
# (for example 0VK-43 -> T6GY-Y at 8.013 LY for an 8.0 LY Black Ops).
# Keep only a microscopic floating-point epsilon, never a gameplay allowance.
JUMP_RANGE_EPSILON_LY = 1e-9


@dataclass(frozen=True)
class JumpProfile:
    key: str
    label: str
    base_range_ly: float
    smt_max_range_ly: float


JUMP_PROFILES: dict[str, JumpProfile] = {
    "super_titan": JumpProfile("super_titan", "Supercarrier / Titan", 3.0, 6.0),
    "carrier_dread_fax": JumpProfile("carrier_dread_fax", "Carrier / Dreadnought / FAX", 3.5, 7.0),
    "command_carrier": JumpProfile("command_carrier", "Command Carrier", 3.75, 7.5),
    "black_ops": JumpProfile("black_ops", "Black Ops", 4.0, 8.0),
    "jump_freighter_rorqual": JumpProfile("jump_freighter_rorqual", "Jump Freighter / Rorqual", 5.0, 10.0),
}


def jump_profile_range_ly(profile_key: str, jump_drive_calibration: int) -> float:
    profile = JUMP_PROFILES.get(profile_key, JUMP_PROFILES["black_ops"])
    level = max(0, min(5, int(jump_drive_calibration)))
    return profile.base_range_ly * (1.0 + 0.20 * level)


@dataclass(frozen=True)
class HybridStep:
    from_system: str
    to_system: str
    kind: str
    distance_ly: float = 0.0
    ansiblex_id: str = ""

    def to_dict(self) -> dict[str, object]:
        return {
            "from": self.from_system,
            "to": self.to_system,
            "kind": self.kind,
            "distance_ly": self.distance_ly,
            "ansiblex_id": self.ansiblex_id,
        }


@dataclass(frozen=True)
class GateTravelRoute:
    systems: tuple[str, ...]
    steps: tuple[HybridStep, ...]

    @property
    def gate_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "gate")

    @property
    def ansiblex_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "ansiblex")

    @property
    def wormhole_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "wormhole")

    @property
    def total_steps(self) -> int:
        return len(self.steps)


@dataclass(frozen=True)
class CynoSupportSegment:
    """One stage of the cyno pilot's independent support itinerary."""

    role: str
    black_ops_from: str
    black_ops_to: str
    black_ops_kind: str
    systems: tuple[str, ...]
    steps: tuple[HybridStep, ...]
    available: bool = True

    def to_dict(self) -> dict[str, object]:
        return {
            "role": self.role,
            "black_ops_from": self.black_ops_from,
            "black_ops_to": self.black_ops_to,
            "black_ops_kind": self.black_ops_kind,
            "systems": list(self.systems),
            "steps": [step.to_dict() for step in self.steps],
            "available": self.available,
        }


@dataclass(frozen=True)
class CynoSupportRoute:
    """Cyno support itinerary following the jump ship's actual waypoints."""

    systems: tuple[str, ...]
    steps: tuple[HybridStep, ...]
    segments: tuple[CynoSupportSegment, ...]

    @property
    def gate_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "gate")

    @property
    def ansiblex_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "ansiblex")

    @property
    def bridge_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "bridge")

    @property
    def total_steps(self) -> int:
        return len(self.steps)

    @property
    def available(self) -> bool:
        return all(segment.available for segment in self.segments)

    @property
    def unavailable_segments(self) -> tuple[CynoSupportSegment, ...]:
        return tuple(segment for segment in self.segments if not segment.available)


@dataclass(frozen=True)
class GateMultiStopRoute:
    """A gate/Ansiblex itinerary that visits several requested systems."""

    targets: tuple[str, ...]
    systems: tuple[str, ...]
    steps: tuple[HybridStep, ...]
    target_route_indexes: tuple[int, ...]

    @property
    def gate_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "gate")

    @property
    def ansiblex_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "ansiblex")

    @property
    def total_steps(self) -> int:
        return len(self.steps)


@dataclass(frozen=True)
class HybridRoute:
    systems: tuple[str, ...]
    steps: tuple[HybridStep, ...]
    maximum_range_ly: float
    normal_gate_budget_count: int | None = None

    @property
    def jump_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "jump")

    @property
    def gate_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "gate")

    @property
    def ansiblex_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "ansiblex")

    @property
    def gate_budget_count(self) -> int:
        # Mandatory gate travel after entering highsec is not part of the
        # optional low/null hybrid-gate allowance selected by the user.
        if self.normal_gate_budget_count is None:
            return self.gate_count
        return max(0, int(self.normal_gate_budget_count))

    @property
    def jump_leg_distances_ly(self) -> tuple[float, ...]:
        return tuple(step.distance_ly for step in self.steps if step.kind == "jump")

    @property
    def total_jump_distance_ly(self) -> float:
        return sum(self.jump_leg_distances_ly)

    @property
    def score(self) -> tuple[int, int, int, float]:
        return (self.jump_count, self.gate_count, self.ansiblex_count, self.total_jump_distance_ly)


@dataclass(frozen=True)
class HybridMultiStopRoute:
    targets: tuple[str, ...]
    systems: tuple[str, ...]
    steps: tuple[HybridStep, ...]
    target_route_indexes: tuple[int, ...]
    maximum_range_ly: float

    @property
    def jump_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "jump")

    @property
    def gate_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "gate")

    @property
    def ansiblex_count(self) -> int:
        return sum(1 for step in self.steps if step.kind == "ansiblex")

    @property
    def jump_leg_distances_ly(self) -> tuple[float, ...]:
        return tuple(step.distance_ly for step in self.steps if step.kind == "jump")

    @property
    def total_jump_distance_ly(self) -> float:
        return sum(self.jump_leg_distances_ly)
EXCLUDED_JUMP_REGIONS = {
    "pochven",
    "a821-a",
    "j7hz-f",
    "uua-f4",
}


@dataclass(frozen=True)
class JumpRoute:
    systems: tuple[str, ...]
    leg_distances_ly: tuple[float, ...]
    maximum_range_ly: float

    @property
    def jump_count(self) -> int:
        return len(self.leg_distances_ly)

    @property
    def total_distance_ly(self) -> float:
        return sum(self.leg_distances_ly)


@dataclass(frozen=True)
class MultiStopRoute:
    targets: tuple[str, ...]
    systems: tuple[str, ...]
    leg_distances_ly: tuple[float, ...]
    target_route_indexes: tuple[int, ...]
    maximum_range_ly: float

    @property
    def jump_count(self) -> int:
        return len(self.leg_distances_ly)

    @property
    def total_distance_ly(self) -> float:
        return sum(self.leg_distances_ly)


def black_ops_range_ly(jump_drive_calibration: int) -> float:
    level = max(0, min(5, int(jump_drive_calibration)))
    return jump_profile_range_ly("black_ops", level)


def _position(
    system_details: dict[str, dict[str, object]],
    system_name: str,
) -> tuple[float, float, float] | None:
    details = system_details.get(system_name.strip().upper())
    if not isinstance(details, dict):
        return None
    value = details.get("position")
    if not isinstance(value, list) or len(value) != 3:
        return None
    try:
        return float(value[0]), float(value[1]), float(value[2])
    except (TypeError, ValueError):
        return None


def distance_ly(
    system_details: dict[str, dict[str, object]],
    origin: str,
    destination: str,
) -> float | None:
    origin_position = _position(system_details, origin)
    destination_position = _position(system_details, destination)
    if origin_position is None or destination_position is None:
        return None
    meters = math.dist(origin_position, destination_position)
    return meters / EVE_LIGHT_YEAR_METERS


def gate_route(
    stargates: dict[str, list[str]],
    origin: str,
    destination: str,
) -> tuple[str, ...]:
    start = origin.strip().upper()
    target = destination.strip().upper()
    if not start or not target:
        return ()
    if start == target:
        return (start,)
    queue: deque[str] = deque([start])
    parent: dict[str, str | None] = {start: None}
    while queue:
        current = queue.popleft()
        for neighbor in stargates.get(current, []):
            normalized = neighbor.upper()
            if normalized in parent:
                continue
            parent[normalized] = current
            if normalized == target:
                path = [target]
                while parent[path[-1]] is not None:
                    path.append(str(parent[path[-1]]))
                return tuple(reversed(path))
            queue.append(normalized)
    return ()


def plan_gate_route_with_ansiblex(
    stargates: dict[str, list[str]],
    ansiblex_links: Iterable[AnsiblexLink],
    origin: str,
    destination: str,
    character_id: int | None = None,
    use_ansiblex: bool = True,
    *,
    wormhole_connections: Iterable[dict[str, object]] = (),
    use_wormholes: bool = False,
) -> GateTravelRoute | None:
    """Find the shortest gate route with optional Ansiblex and wormhole shortcuts.

    EVE-Scout Thera/Turnur rows and direct Pathfinder wormhole edges are both
    supported. Wormholes are opt-in because ESI waypoints cannot represent the
    crossing itself.
    """
    start = origin.strip().upper()
    target = destination.strip().upper()
    if not start or not target:
        return None
    if start == target:
        return GateTravelRoute((start,), ())

    ansiblex_graph = (
        ansiblex_adjacency(ansiblex_links, character_id) if use_ansiblex else {}
    )
    wormhole_graph: dict[str, list[str]] = {}
    if use_wormholes:
        for raw in wormhole_connections:
            if not isinstance(raw, dict):
                continue
            status = str(raw.get("status", "active") or "active").casefold()
            if status in {"expired", "closed", "dead"}:
                continue
            # EVE-Scout rows are K-space endpoint <-> synthetic THERA/TURNUR
            # hub edges. Pathfinder rows are direct source <-> target wormholes
            # and may include J-space nodes. Both are valid graph transitions.
            source = str(raw.get("source", "") or "").strip().upper()
            target_name = str(raw.get("target", "") or "").strip().upper()
            if source and target_name and source != target_name:
                wormhole_graph.setdefault(source, []).append(target_name)
                wormhole_graph.setdefault(target_name, []).append(source)
                continue
            system = str(raw.get("system", "") or "").strip().upper()
            hub = str(raw.get("hub", "") or "").strip().upper()
            if not system or hub not in {"THERA", "TURNUR"}:
                continue
            wormhole_graph.setdefault(system, []).append(hub)
            wormhole_graph.setdefault(hub, []).append(system)
    # Cost policy: shortest route first.  When the number of travel steps is
    # tied, prefer free ordinary gates over paid/special shortcuts.  This is
    # especially important for cyno-support routing: two gates must beat an
    # equally long Ansiblex/bridge-assisted itinerary so the planner does not
    # waste fuel/bridge resources or blue-timer budget for no time saving.
    # tuple = total steps, shortcut crossings, Ansiblex crossings, wormholes
    best: dict[str, tuple[int, int, int, int]] = {start: (0, 0, 0, 0)}
    parent: dict[str, tuple[str, HybridStep] | None] = {start: None}
    frontier: list[tuple[int, int, int, int, str]] = [(0, 0, 0, 0, start)]

    while frontier:
        steps_used, shortcuts_used, ansiblex_used, wormholes_used, current = heapq.heappop(frontier)
        current_cost = best.get(current)
        if current_cost != (steps_used, shortcuts_used, ansiblex_used, wormholes_used):
            continue
        if current == target:
            break

        transitions: list[tuple[str, HybridStep, tuple[int, int, int, int]]] = []
        for neighbor, link in ansiblex_graph.get(current, ()):
            transitions.append((
                neighbor,
                HybridStep(current, neighbor, "ansiblex", 0.0, link.id),
                (1, 1, 1, 0),
            ))
        for neighbor in stargates.get(current, ()):
            normalized = str(neighbor).strip().upper()
            if normalized:
                transitions.append((
                    normalized,
                    HybridStep(current, normalized, "gate"),
                    (1, 0, 0, 0),
                ))
        for neighbor in wormhole_graph.get(current, ()):
            transitions.append((
                neighbor,
                HybridStep(current, neighbor, "wormhole"),
                (1, 1, 0, 1),
            ))

        for neighbor, step, delta in transitions:
            candidate = tuple(current_cost[index] + delta[index] for index in range(4))
            existing = best.get(neighbor)
            if existing is not None and candidate >= existing:
                continue
            best[neighbor] = candidate
            parent[neighbor] = (current, step)
            heapq.heappush(frontier, (*candidate, neighbor))

    if target not in parent:
        return None
    steps: list[HybridStep] = []
    cursor = target
    while parent[cursor] is not None:
        previous, step = parent[cursor]  # type: ignore[misc]
        steps.append(step)
        cursor = previous
    steps.reverse()
    systems = [start]
    systems.extend(step.to_system for step in steps)
    return GateTravelRoute(tuple(systems), tuple(steps))


def plan_cyno_support_route(
    stargates: dict[str, list[str]],
    ansiblex_links: Iterable[AnsiblexLink],
    cyno_origin: str,
    black_ops_steps: Iterable[HybridStep],
    character_id: int | None = None,
    use_ansiblex: bool = True,
    *,
    system_details: dict[str, dict[str, object]] | None = None,
    pharolux_beacons: Iterable[dict[str, object]] = (),
    maximum_range_ly: float = 0.0,
    use_pharolux: bool = False,
    allow_pharolux_bridge: bool = False,
    nearby_step_limit: int = 2,
) -> CynoSupportRoute:
    """Plan the cyno pilot's *independent* support itinerary.

    A cyno ship never rides a normal jump-drive leg with the jump ship.  It
    must reach the next jump waypoint by gates/Ansiblex first, light the cyno,
    and only then can the jump ship or conduit group arrive.

    The only supported bridge shortcut is an explicitly selected Pharolux
    option.  In that case a bridge-capable Black Ops/Titan may bridge the cyno
    from the jump origin to the beacon, after which the cyno travels the
    configured short gate/Ansiblex tail to the real waypoint.
    """

    black_ops_steps_tuple = tuple(black_ops_steps)
    links = tuple(ansiblex_links)
    origin = str(cyno_origin or "").strip().upper()
    current = origin
    combined_systems: list[str] = [origin] if origin else []
    combined_steps: list[HybridStep] = []
    segments: list[CynoSupportSegment] = []

    options_by_leg: dict[int, list[dict[str, object]]] = {}
    if (
        use_pharolux
        and allow_pharolux_bridge
        and isinstance(system_details, dict)
        and maximum_range_ly > 0.0
    ):
        for option in pharolux_support_options(
            system_details,
            stargates,
            links,
            black_ops_steps_tuple,
            pharolux_beacons,
            maximum_range_ly,
            character_id,
            use_ansiblex,
            nearby_step_limit,
        ):
            try:
                leg_index = int(option.get("leg_index", 0) or 0)
            except (TypeError, ValueError):
                continue
            if leg_index > 0 and bool(option.get("route_available", False)):
                options_by_leg.setdefault(leg_index, []).append(option)

    def append_segment(
        role: str,
        black_ops_step: HybridStep,
        route_systems: tuple[str, ...],
        route_steps: tuple[HybridStep, ...],
        available: bool = True,
    ) -> None:
        nonlocal current
        segments.append(
            CynoSupportSegment(
                role=role,
                black_ops_from=black_ops_step.from_system,
                black_ops_to=black_ops_step.to_system,
                black_ops_kind=black_ops_step.kind,
                systems=route_systems,
                steps=route_steps,
                available=available,
            )
        )
        for system in route_systems:
            normalized = str(system or "").strip().upper()
            if normalized and (not combined_systems or combined_systems[-1] != normalized):
                combined_systems.append(normalized)
        combined_steps.extend(route_steps)
        if available and route_systems:
            current = str(route_systems[-1] or "").strip().upper()

    def gate_route(start: str, target: str) -> GateTravelRoute | None:
        start = str(start or "").strip().upper()
        target = str(target or "").strip().upper()
        if not start or not target:
            return None
        if start == target:
            return GateTravelRoute((start,), ())
        return plan_gate_route_with_ansiblex(
            stargates, links, start, target, character_id, use_ansiblex
        )

    for leg_index, step in enumerate(black_ops_steps_tuple, start=1):
        step_from = str(step.from_system or "").strip().upper()
        step_to = str(step.to_system or "").strip().upper()
        if not current:
            current = step_from
            if current and not combined_systems:
                combined_systems.append(current)

        if step.kind == "jump":
            normal = gate_route(current, step_to)
            normal_cost = normal.total_steps if normal is not None else 1_000_000

            chosen_pharolux: tuple[dict[str, object], GateTravelRoute, tuple[HybridStep, ...], tuple[str, ...]] | None = None
            for option in options_by_leg.get(leg_index, []):
                if str(option.get("jump_from", "") or "").strip().upper() != step_from:
                    continue
                if str(option.get("waypoint", "") or "").strip().upper() != step_to:
                    continue
                beacon_system = str(option.get("system", "") or "").strip().upper()
                if not beacon_system:
                    continue
                staging = gate_route(current, step_from)
                if staging is None:
                    continue
                raw_tail = option.get("cyno_steps", [])
                tail_steps: list[HybridStep] = []
                if isinstance(raw_tail, list):
                    for raw in raw_tail:
                        if not isinstance(raw, dict):
                            continue
                        tail_steps.append(HybridStep(
                            str(raw.get("from", "") or "").strip().upper(),
                            str(raw.get("to", "") or "").strip().upper(),
                            str(raw.get("kind", "gate") or "gate").casefold(),
                            float(raw.get("distance_ly", 0.0) or 0.0),
                            str(raw.get("ansiblex_id", "") or ""),
                        ))
                bridge = HybridStep(
                    step_from, beacon_system, "bridge",
                    float(option.get("bridge_distance_ly", 0.0) or 0.0),
                    str(option.get("structure_id", "") or ""),
                )
                candidate_steps = tuple(staging.steps) + (bridge,) + tuple(tail_steps)
                candidate_systems: list[str] = list(staging.systems)
                if not candidate_systems:
                    candidate_systems = [current] if current else [step_from]
                for name in (beacon_system, *[tail.to_system for tail in tail_steps]):
                    if name and candidate_systems[-1] != name:
                        candidate_systems.append(name)
                if candidate_systems[-1] != step_to:
                    continue
                candidate_cost = len(candidate_steps)
                exact = bool(option.get("exact_waypoint", False))
                comparison = (candidate_cost, 0 if exact else 1, beacon_system)
                if chosen_pharolux is None:
                    chosen_pharolux = (option, staging, candidate_steps, tuple(candidate_systems))
                else:
                    previous = chosen_pharolux[0]
                    previous_cost = len(chosen_pharolux[2])
                    previous_comparison = (
                        previous_cost,
                        0 if bool(previous.get("exact_waypoint", False)) else 1,
                        str(previous.get("system", "") or ""),
                    )
                    if comparison < previous_comparison:
                        chosen_pharolux = (option, staging, candidate_steps, tuple(candidate_systems))

            # Every jump leg may use its own Pharolux. There is deliberately no
            # global bridge-count cap; a shortcut is selected only when it really
            # reduces the cyno pilot's remaining travel for this leg.
            # A Pharolux bridge is a shortcut, not a tie-break winner.  If the
            # cyno can reach the waypoint in the same number of steps by gates,
            # keep the free gate route.  Bridge only when it strictly saves travel.
            if chosen_pharolux is not None and len(chosen_pharolux[2]) < normal_cost:
                append_segment(
                    "pharolux_bridge_then_travel",
                    step,
                    chosen_pharolux[3],
                    chosen_pharolux[2],
                    True,
                )
            elif normal is not None:
                append_segment(
                    "travel_ahead_to_cyno_waypoint",
                    step,
                    normal.systems,
                    normal.steps,
                    True,
                )
            else:
                append_segment(
                    "unreachable_cyno_waypoint",
                    step,
                    (),
                    (),
                    False,
                )
            continue

        if current != step_from:
            staging = gate_route(current, step_from)
            append_segment(
                "rejoin_jump_ship",
                step,
                staging.systems if staging is not None else (),
                staging.steps if staging is not None else (),
                staging is not None,
            )
            if staging is None:
                continue
        append_segment(
            "travel_together",
            step,
            (step_from, step_to),
            (step,),
            True,
        )

    if not combined_systems:
        first = black_ops_steps_tuple[0].from_system if black_ops_steps_tuple else origin
        if first:
            combined_systems.append(str(first).strip().upper())
    return CynoSupportRoute(
        systems=tuple(combined_systems),
        steps=tuple(combined_steps),
        segments=tuple(segments),
    )

def pharolux_support_options(
    system_details: dict[str, dict[str, object]],
    stargates: dict[str, list[str]],
    ansiblex_links: Iterable[AnsiblexLink],
    black_ops_steps: Iterable[HybridStep],
    beacons: Iterable[dict[str, object]],
    maximum_range_ly: float,
    character_id: int | None = None,
    use_ansiblex: bool = True,
    nearby_step_limit: int = 2,
) -> list[dict[str, object]]:
    """Return Pharolux alternatives near each planned jump waypoint.

    A bridge-capable Black Ops/Titan can send the cyno ship from the jump
    origin to an already discovered Pharolux within range. The jump ship stays
    at the origin while the cyno uses up to the configured number of
    gate/Ansiblex steps to reach the actual cyno waypoint.
    """

    limit = max(0, min(20, int(nearby_step_limit)))
    maximum = max(0.0, float(maximum_range_ly))
    options: list[dict[str, object]] = []
    seen: set[tuple[int, int, str, str]] = set()
    for leg_index, step in enumerate(black_ops_steps, start=1):
        if step.kind != "jump":
            continue
        jump_from = step.from_system.strip().upper()
        waypoint = step.to_system.strip().upper()
        if not jump_from or not waypoint:
            continue
        for beacon in beacons:
            system = str(beacon.get("system", "") or "").strip().upper()
            try:
                structure_id = int(beacon.get("structure_id", 0) or 0)
                system_id = int(beacon.get("system_id", 0) or 0)
            except (TypeError, ValueError):
                continue
            if not system or system == jump_from:
                continue
            details = system_details.get(system)
            if not isinstance(details, dict) or not _valid_jump_destination(system, details):
                continue
            bridge_distance = distance_ly(system_details, jump_from, system)
            if bridge_distance is None or bridge_distance > maximum + JUMP_RANGE_EPSILON_LY:
                continue
            support_route = plan_gate_route_with_ansiblex(
                stargates,
                ansiblex_links,
                system,
                waypoint,
                character_id,
                use_ansiblex,
            )
            if support_route is None or support_route.total_steps > limit:
                continue
            key = (leg_index, structure_id, jump_from, waypoint)
            if key in seen:
                continue
            seen.add(key)
            options.append({
                "leg_index": leg_index,
                "jump_from": jump_from,
                "waypoint": waypoint,
                "character_id": int(character_id or 0),
                "structure_id": structure_id,
                "name": str(beacon.get("name", "") or "Pharolux"),
                "system": system,
                "system_id": system_id,
                "distance": support_route.total_steps,
                "gate_count": support_route.gate_count,
                "ansiblex_count": support_route.ansiblex_count,
                "bridge_distance_ly": bridge_distance,
                "cyno_route": list(support_route.systems),
                "cyno_steps": [item.to_dict() for item in support_route.steps],
                "hybrid_route": list(support_route.systems),
                "hybrid_steps": [item.to_dict() for item in support_route.steps],
                "route_available": True,
                "exact_waypoint": system == waypoint,
            })
    return sorted(
        options,
        key=lambda item: (
            int(item.get("leg_index", 999) or 999),
            int(item.get("distance", 999) or 999),
            float(item.get("bridge_distance_ly", 999.0) or 999.0),
            str(item.get("system", "")),
        ),
    )


HIGHSEC_CAPABLE_JUMP_FREIGHTERS = {"ARK", "RHEA", "ANSHAR", "NOMAD"}


def is_highsec_system(
    system_details: dict[str, dict[str, object]], system_name: str
) -> bool:
    details = system_details.get(str(system_name or "").strip().upper())
    if not isinstance(details, dict):
        return False
    try:
        # PEARL already uses 0.45 as the real-security boundary for displayed
        # 0.5 highsec versus jump-drive destinations. Keep one definition.
        return float(details.get("security", -1.0)) >= 0.45
    except (TypeError, ValueError):
        return False


def jump_ship_can_enter_highsec(profile_key: str, ship_name: str = "") -> bool:
    profile = str(profile_key or "").strip()
    ship = str(ship_name or "").strip().upper()
    if profile == "black_ops":
        return True
    if profile == "jump_freighter_rorqual":
        return ship in HIGHSEC_CAPABLE_JUMP_FREIGHTERS
    return False


def _valid_jump_destination(name: str, details: dict[str, object]) -> bool:
    try:
        system_id = int(details.get("id", 0))
        security = float(details.get("security", 1.0))
    except (TypeError, ValueError):
        return False
    region = str(details.get("region", "")).casefold()
    return (
        30_000_000 <= system_id <= 30_999_999
        and security < 0.45
        and region not in EXCLUDED_JUMP_REGIONS
        and _position({name: details}, name) is not None
    )


def plan_black_ops_route(
    system_details: dict[str, dict[str, object]],
    origin: str,
    destination: str,
    jump_drive_calibration: int = 5,
) -> JumpRoute | None:
    start = origin.strip().upper()
    target = destination.strip().upper()
    if start == target and _position(system_details, start) is not None:
        return JumpRoute((start,), (), black_ops_range_ly(jump_drive_calibration))
    if _position(system_details, start) is None:
        return None
    target_details = system_details.get(target)
    if not isinstance(target_details, dict) or not _valid_jump_destination(target, target_details):
        return None

    maximum_range_ly = black_ops_range_ly(jump_drive_calibration)
    maximum_range_m = maximum_range_ly * EVE_LIGHT_YEAR_METERS
    candidates = {
        name: details
        for name, details in system_details.items()
        if _valid_jump_destination(name, details)
    }

    buckets: dict[tuple[int, int, int], list[str]] = {}
    positions: dict[str, tuple[float, float, float]] = {}
    for name, details in candidates.items():
        position = _position({name: details}, name)
        if position is None:
            continue
        positions[name] = position
        bucket = tuple(math.floor(axis / maximum_range_m) for axis in position)
        buckets.setdefault(bucket, []).append(name)
    start_position = _position(system_details, start)
    if start_position is None:
        return None
    positions[start] = start_position

    def neighbors(name: str) -> list[tuple[str, float]]:
        position = positions[name]
        center = tuple(math.floor(axis / maximum_range_m) for axis in position)
        found: list[tuple[str, float]] = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for candidate in buckets.get(
                        (center[0] + dx, center[1] + dy, center[2] + dz),
                        [],
                    ):
                        if candidate == name:
                            continue
                        meters = math.dist(position, positions[candidate])
                        if meters <= maximum_range_m:
                            found.append((candidate, meters / EVE_LIGHT_YEAR_METERS))
        return found

    def heuristic(name: str) -> int:
        direct = math.dist(positions[name], positions[target])
        return math.ceil(direct / maximum_range_m)

    frontier: list[tuple[int, int, str]] = [(heuristic(start), 0, start)]
    parent: dict[str, str | None] = {start: None}
    leg_from_parent: dict[str, float] = {}
    best_cost: dict[str, int] = {start: 0}
    while frontier:
        _score, cost, current = heapq.heappop(frontier)
        if current == target:
            names = [target]
            legs: list[float] = []
            while parent[names[-1]] is not None:
                legs.append(leg_from_parent[names[-1]])
                names.append(str(parent[names[-1]]))
            names.reverse()
            legs.reverse()
            return JumpRoute(tuple(names), tuple(legs), maximum_range_ly)
        if cost != best_cost.get(current):
            continue
        for neighbor, leg_distance in neighbors(current):
            new_cost = cost + 1
            if new_cost >= best_cost.get(neighbor, 1_000_000):
                continue
            best_cost[neighbor] = new_cost
            parent[neighbor] = current
            leg_from_parent[neighbor] = leg_distance
            heapq.heappush(
                frontier,
                (new_cost + heuristic(neighbor), new_cost, neighbor),
            )
    return None


def plan_gate_multi_stop_route(
    stargates: dict[str, list[str]],
    ansiblex_links: Iterable[AnsiblexLink],
    origin: str,
    destinations: list[str] | tuple[str, ...],
    character_id: int | None = None,
    use_ansiblex: bool = False,
    final_destination: str = "",
    preserve_order: bool = False,
) -> GateMultiStopRoute | None:
    """Find a short gate itinerary visiting every destination once.

    Up to ten unique destinations use an exact dynamic-programming solution.
    Larger sets use a deterministic nearest-next strategy.  A requested final
    destination is preserved as the last stop without changing the previously
    calculated plan when the active escalation list later becomes smaller.
    """

    start = origin.strip().upper()
    targets = tuple(
        dict.fromkeys(value.strip().upper() for value in destinations if value.strip())
    )
    if not start or not targets:
        return None

    nodes = (start,) + targets
    routes: dict[tuple[int, int], GateTravelRoute] = {}
    for source_index, source in enumerate(nodes):
        for target_index in range(1, len(nodes)):
            if source_index == target_index:
                continue
            route = plan_gate_route_with_ansiblex(
                stargates,
                ansiblex_links,
                source,
                nodes[target_index],
                character_id,
                use_ansiblex,
            )
            if route is not None:
                routes[(source_index, target_index)] = route

    count = len(targets)
    if any((0, index) not in routes for index in range(1, count + 1)):
        return None

    final_name = final_destination.strip().upper()
    final_index = (targets.index(final_name) + 1) if final_name in targets else 0

    def score(route: GateTravelRoute) -> tuple[int, int, int]:
        # Equal-length multi-stop legs prefer fewer paid Ansiblex crossings.
        # Gate count is only a final deterministic tiebreaker because with the
        # same total step count, fewer Ansiblex naturally means more gates.
        return route.total_steps, route.ansiblex_count, route.gate_count

    order: tuple[int, ...]
    if preserve_order:
        order = tuple(range(1, count + 1))
        current_index = 0
        for target_index in order:
            if (current_index, target_index) not in routes:
                return None
            current_index = target_index
    elif count <= 10:
        best: dict[
            tuple[int, int],
            tuple[tuple[int, int, int], tuple[int, ...]],
        ] = {}
        for index in range(1, count + 1):
            route = routes[(0, index)]
            best[(1 << (index - 1), index)] = (score(route), (index,))

        for mask in range(1, 1 << count):
            for last in range(1, count + 1):
                current = best.get((mask, last))
                if current is None:
                    continue
                for next_index in range(1, count + 1):
                    bit = 1 << (next_index - 1)
                    leg = routes.get((last, next_index))
                    if mask & bit or leg is None:
                        continue
                    leg_score = score(leg)
                    candidate_score = tuple(
                        current[0][position] + leg_score[position]
                        for position in range(3)
                    )
                    candidate = (candidate_score, current[1] + (next_index,))
                    key = (mask | bit, next_index)
                    existing = best.get(key)
                    if existing is None or candidate[0] < existing[0]:
                        best[key] = candidate

        complete_mask = (1 << count) - 1
        complete = [
            value
            for (mask, last), value in best.items()
            if mask == complete_mask and (not final_index or last == final_index)
        ]
        if not complete:
            return None
        order = min(complete, key=lambda value: value[0])[1]
    else:
        remaining = set(range(1, count + 1))
        chosen: list[int] = []
        current = 0
        while remaining:
            candidates = (
                remaining - {final_index}
                if final_index and len(remaining) > 1
                else remaining
            )
            options = [
                (score(routes[(current, index)]), index)
                for index in candidates
                if (current, index) in routes
            ]
            if not options:
                return None
            _route_score, next_index = min(options)
            chosen.append(next_index)
            remaining.remove(next_index)
            current = next_index
        order = tuple(chosen)

    combined_systems = [start]
    combined_steps: list[HybridStep] = []
    target_indexes: list[int] = []
    ordered_targets: list[str] = []
    current_index = 0
    for target_index in order:
        route = routes[(current_index, target_index)]
        combined_steps.extend(route.steps)
        combined_systems.extend(route.systems[1:])
        target_indexes.append(len(combined_systems) - 1)
        ordered_targets.append(nodes[target_index])
        current_index = target_index

    return GateMultiStopRoute(
        targets=tuple(ordered_targets),
        systems=tuple(combined_systems),
        steps=tuple(combined_steps),
        target_route_indexes=tuple(target_indexes),
    )


def plan_multi_stop_route(
    system_details: dict[str, dict[str, object]],
    origin: str,
    destinations: list[str] | tuple[str, ...],
    jump_drive_calibration: int = 5,
) -> MultiStopRoute | None:
    """Find the fewest-jump route that visits each distinct destination once.

    Up to ten stops use an exact dynamic-programming solution.  Larger lists
    use a deterministic nearest-next route so the UI remains responsive.
    """
    start = origin.strip().upper()
    targets = tuple(dict.fromkeys(item.strip().upper() for item in destinations if item.strip()))
    if not start or not targets:
        return None

    nodes = (start,) + targets
    routes: dict[tuple[int, int], JumpRoute] = {}
    for source_index, source in enumerate(nodes):
        for target_index in range(1, len(nodes)):
            if source_index == target_index:
                continue
            route = plan_black_ops_route(
                system_details,
                source,
                nodes[target_index],
                jump_drive_calibration,
            )
            if route is not None:
                routes[(source_index, target_index)] = route

    target_count = len(targets)
    if any((0, index) not in routes for index in range(1, target_count + 1)):
        return None

    order: tuple[int, ...]
    if target_count <= 10:
        # (visited mask, final node) -> (jump count, distance, ordered nodes)
        best: dict[tuple[int, int], tuple[int, float, tuple[int, ...]]] = {}
        for index in range(1, target_count + 1):
            route = routes[(0, index)]
            best[(1 << (index - 1), index)] = (
                route.jump_count,
                route.total_distance_ly,
                (index,),
            )
        for mask in range(1, 1 << target_count):
            for last in range(1, target_count + 1):
                current = best.get((mask, last))
                if current is None:
                    continue
                for next_index in range(1, target_count + 1):
                    bit = 1 << (next_index - 1)
                    leg = routes.get((last, next_index))
                    if mask & bit or leg is None:
                        continue
                    candidate = (
                        current[0] + leg.jump_count,
                        current[1] + leg.total_distance_ly,
                        current[2] + (next_index,),
                    )
                    key = (mask | bit, next_index)
                    existing = best.get(key)
                    if existing is None or candidate[:2] < existing[:2]:
                        best[key] = candidate
        complete_mask = (1 << target_count) - 1
        complete = [
            value for (mask, _last), value in best.items()
            if mask == complete_mask
        ]
        if not complete:
            return None
        order = min(complete, key=lambda value: value[:2])[2]
    else:
        remaining = set(range(1, target_count + 1))
        chosen: list[int] = []
        current = 0
        while remaining:
            available = [
                (routes[(current, index)].jump_count,
                 routes[(current, index)].total_distance_ly,
                 index)
                for index in remaining
                if (current, index) in routes
            ]
            if not available:
                return None
            _jumps, _distance, next_index = min(available)
            chosen.append(next_index)
            remaining.remove(next_index)
            current = next_index
        order = tuple(chosen)

    combined_systems = [start]
    combined_legs: list[float] = []
    route_indexes: list[int] = []
    ordered_targets: list[str] = []
    current_index = 0
    for target_index in order:
        route = routes[(current_index, target_index)]
        combined_systems.extend(route.systems[1:])
        combined_legs.extend(route.leg_distances_ly)
        route_indexes.append(len(combined_systems) - 1)
        ordered_targets.append(nodes[target_index])
        current_index = target_index

    return MultiStopRoute(
        targets=tuple(ordered_targets),
        systems=tuple(combined_systems),
        leg_distances_ly=tuple(combined_legs),
        target_route_indexes=tuple(route_indexes),
        maximum_range_ly=black_ops_range_ly(jump_drive_calibration),
    )


def _jump_neighbor_index(
    system_details: dict[str, dict[str, object]],
    maximum_range_ly: float,
) -> tuple[
    dict[str, tuple[float, float, float]],
    dict[tuple[int, int, int], list[str]],
    float,
]:
    maximum_range_m = float(maximum_range_ly) * EVE_LIGHT_YEAR_METERS
    positions: dict[str, tuple[float, float, float]] = {}
    buckets: dict[tuple[int, int, int], list[str]] = {}
    for name, details in system_details.items():
        if not _valid_jump_destination(name, details):
            continue
        position = _position({name: details}, name)
        if position is None:
            continue
        positions[name] = position
        bucket = tuple(math.floor(axis / maximum_range_m) for axis in position)
        buckets.setdefault(bucket, []).append(name)
    return positions, buckets, maximum_range_m


def plan_hybrid_jump_route(
    system_details: dict[str, dict[str, object]],
    stargates: dict[str, list[str]],
    ansiblex_links: Iterable[AnsiblexLink],
    origin: str,
    destination: str,
    profile_key: str = "black_ops",
    jump_drive_calibration: int = 5,
    maximum_gate_jumps: int = 0,
    character_id: int | None = None,
    use_ansiblex: bool = True,
    allow_regional_gates: bool = False,
    allow_highsec_gate_tail: bool = False,
) -> HybridRoute | None:
    """Plan a jump-drive route with optional shortcut gates.

    The search prioritizes fewer jump-drive activations, then fewer gate crossings,
    then fewer Ansiblex crossings and finally shorter jump distance. Ansiblex never
    consumes the normal-gate budget. When ``allow_regional_gates`` is enabled, a
    stargate whose endpoints belong to different regions may also be used without
    consuming that budget. This makes long inter-region gates useful as capital/
    conduit shortcuts while keeping the user's ordinary-gate allowance separate.
    """
    start = origin.strip().upper()
    target = destination.strip().upper()
    if not start or not target or _position(system_details, start) is None:
        return None
    if start == target:
        return HybridRoute((start,), (), jump_profile_range_ly(profile_key, jump_drive_calibration))
    target_details = system_details.get(target)
    if not isinstance(target_details, dict):
        return None

    maximum_range_ly = jump_profile_range_ly(profile_key, jump_drive_calibration)
    jump_positions, buckets, maximum_range_m = _jump_neighbor_index(
        system_details, maximum_range_ly
    )
    start_position = _position(system_details, start)
    target_position = _position(system_details, target)
    if start_position is None or target_position is None:
        return None
    jump_positions.setdefault(start, start_position)
    # A gate or Ansiblex can place the ship in a system that is not a valid jump
    # destination. It still needs a coordinate to calculate the next jump.
    for name, details in system_details.items():
        if name in jump_positions:
            continue
        position = _position({name: details}, name)
        if position is not None:
            jump_positions[name] = position

    ansiblex_graph = ansiblex_adjacency(ansiblex_links, character_id) if use_ansiblex else {}
    maximum_gates = max(0, min(50, int(maximum_gate_jumps)))
    target_highsec = bool(allow_highsec_gate_tail and is_highsec_system(system_details, target))
    start_highsec_tail = bool(target_highsec and is_highsec_system(system_details, start))
    jump_neighbors_cache: dict[str, list[tuple[str, float]]] = {}

    def jump_neighbors(name: str) -> list[tuple[str, float]]:
        cached = jump_neighbors_cache.get(name)
        if cached is not None:
            return cached
        position = jump_positions.get(name)
        if position is None:
            return []
        center = tuple(math.floor(axis / maximum_range_m) for axis in position)
        found: list[tuple[str, float]] = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for candidate in buckets.get(
                        (center[0] + dx, center[1] + dy, center[2] + dz), ()
                    ):
                        if candidate == name:
                            continue
                        meters = math.dist(position, jump_positions[candidate])
                        if meters <= maximum_range_m:
                            found.append((candidate, meters / EVE_LIGHT_YEAR_METERS))
        jump_neighbors_cache[name] = found
        return found

    shortcuts_enabled = (
        bool(ansiblex_graph) or maximum_gates > 0 or bool(allow_regional_gates) or target_highsec
    )

    def heuristic(name: str) -> int:
        if shortcuts_enabled:
            # Ansiblex and gates can move farther than a jump-drive leg, so a
            # geometric estimate would overestimate and could discard the best route.
            return 0
        position = jump_positions.get(name)
        if position is None:
            return 0
        direct = math.dist(position, target_position)
        return max(0, math.ceil(direct / maximum_range_m) - 1)

    # state -> lexicographic cost: jumps, gates, ansiblex, jump distance
    start_state = (start, 0, start_highsec_tail)
    best: dict[tuple[str, int, bool], tuple[int, int, int, float]] = {
        start_state: (0, 0, 0, 0.0)
    }
    parent: dict[
        tuple[str, int, bool], tuple[tuple[str, int, bool], HybridStep] | None
    ] = {start_state: None}
    frontier: list[tuple[int, int, int, int, float, str, int, int]] = [
        (heuristic(start), 0, 0, 0, 0.0, start, 0, int(start_highsec_tail))
    ]
    final_state: tuple[str, int, bool] | None = None

    while frontier:
        (_estimated_jumps, jumps, gates_used, ansiblex_used, jump_distance,
         current, state_gates, tail_flag) = heapq.heappop(frontier)
        in_highsec_tail = bool(tail_flag)
        state = (current, state_gates, in_highsec_tail)
        current_cost = best.get(state)
        if current_cost is None or (
            current_cost[0] != jumps
            or current_cost[1] != gates_used
            or current_cost[2] != ansiblex_used
            or abs(current_cost[3] - jump_distance) > 1e-9
        ):
            continue
        if current == target:
            final_state = state
            break

        transitions: list[
            tuple[str, int, bool, HybridStep, tuple[int, int, int, float]]
        ] = []
        if not in_highsec_tail:
            for neighbor, ly in jump_neighbors(current):
                transitions.append((
                    neighbor, state_gates, False,
                    HybridStep(current, neighbor, "jump", ly),
                    (1, 0, 0, ly),
                ))
            for neighbor, link in ansiblex_graph.get(current, ()):
                transitions.append((
                    neighbor, state_gates, False,
                    HybridStep(current, neighbor, "ansiblex", 0.0, link.id),
                    (0, 0, 1, 0.0),
                ))
        for neighbor in stargates.get(current, ()):
            normalized = str(neighbor).upper()
            neighbor_highsec = is_highsec_system(system_details, normalized)
            current_region = str(system_details.get(current, {}).get("region", "") or "").strip()
            neighbor_region = str(system_details.get(normalized, {}).get("region", "") or "").strip()
            regional_gate = bool(
                current_region and neighbor_region and current_region.casefold() != neighbor_region.casefold()
            )
            if not in_highsec_tail and allow_regional_gates and regional_gate:
                # Regional gates are an independent shortcut class. They count as
                # real gate travel in the route score/display, but do not consume
                # the user's optional ordinary-gate budget.
                transitions.append((
                    normalized, state_gates, False,
                    HybridStep(current, normalized, "gate"),
                    (0, 1, 0, 0.0),
                ))
            elif not in_highsec_tail and state_gates < maximum_gates:
                transitions.append((
                    normalized, state_gates + 1, False,
                    HybridStep(current, normalized, "gate"),
                    (0, 1, 0, 0.0),
                ))
            # Once a highsec-capable ship enters highsec on a route whose target
            # is highsec, the remaining trip is gates only. These mandatory
            # highsec gates do not consume the user's optional hybrid gate budget.
            if target_highsec and neighbor_highsec:
                transitions.append((
                    normalized, state_gates, True,
                    HybridStep(current, normalized, "gate"),
                    (0, 1, 0, 0.0),
                ))

        for neighbor, next_gate_count, next_tail, step, delta in transitions:
            if neighbor not in system_details:
                continue
            candidate = (
                current_cost[0] + delta[0],
                current_cost[1] + delta[1],
                current_cost[2] + delta[2],
                current_cost[3] + delta[3],
            )
            next_state = (neighbor, next_gate_count, next_tail)
            existing = best.get(next_state)
            if existing is not None and candidate >= existing:
                continue
            best[next_state] = candidate
            parent[next_state] = (state, step)
            heapq.heappush(
                frontier,
                (
                    candidate[0] + heuristic(neighbor),
                    candidate[0],
                    candidate[1],
                    candidate[2],
                    candidate[3],
                    neighbor,
                    next_gate_count,
                    int(next_tail),
                ),
            )

    if final_state is None:
        return None
    steps: list[HybridStep] = []
    cursor = final_state
    while parent[cursor] is not None:
        previous, step = parent[cursor]  # type: ignore[misc]
        steps.append(step)
        cursor = previous
    steps.reverse()
    systems = [start]
    systems.extend(step.to_system for step in steps)
    return HybridRoute(
        tuple(systems),
        tuple(steps),
        maximum_range_ly,
        normal_gate_budget_count=final_state[1],
    )


def plan_hybrid_multi_stop_route(
    system_details: dict[str, dict[str, object]],
    stargates: dict[str, list[str]],
    ansiblex_links: Iterable[AnsiblexLink],
    origin: str,
    destinations: list[str] | tuple[str, ...],
    profile_key: str = "black_ops",
    jump_drive_calibration: int = 5,
    maximum_gate_jumps: int = 0,
    character_id: int | None = None,
    use_ansiblex: bool = True,
    allow_regional_gates: bool = False,
    final_destination: str = "",
    preserve_order: bool = False,
    allow_highsec_gate_targets: bool = False,
) -> HybridMultiStopRoute | None:
    start = origin.strip().upper()
    targets = tuple(dict.fromkeys(value.strip().upper() for value in destinations if value.strip()))
    if not start or not targets:
        return None
    nodes = (start,) + targets
    routes: dict[tuple[int, int], HybridRoute] = {}
    for source_index, source in enumerate(nodes):
        for target_index in range(1, len(nodes)):
            if source_index == target_index:
                continue
            route = plan_hybrid_jump_route(
                system_details,
                stargates,
                ansiblex_links,
                source,
                nodes[target_index],
                profile_key,
                jump_drive_calibration,
                maximum_gate_jumps,
                character_id,
                use_ansiblex,
                allow_regional_gates=allow_regional_gates,
                allow_highsec_gate_tail=(
                    allow_highsec_gate_targets
                    and is_highsec_system(system_details, nodes[target_index])
                ),
            )
            if route is not None:
                routes[(source_index, target_index)] = route
    count = len(targets)
    final_name = final_destination.strip().upper()
    final_index = (targets.index(final_name) + 1) if final_name in targets else 0
    if any((0, index) not in routes for index in range(1, count + 1)):
        return None

    def score(route: HybridRoute) -> tuple[int, int, int, float]:
        return route.score

    order: tuple[int, ...]
    if preserve_order:
        order = tuple(range(1, count + 1))
        current_index = 0
        gates_used = 0
        total_gate_budget = max(0, int(maximum_gate_jumps))
        for target_index in order:
            route = routes.get((current_index, target_index))
            if route is None:
                return None
            gates_used += route.gate_budget_count
            if gates_used > total_gate_budget:
                return None
            current_index = target_index
    elif count <= 10:
        # Keep route-quality score and optional gate-budget usage separate.
        # Mandatory highsec gate tails still count as real travel steps, but
        # they do not consume the user's low/null hybrid gate allowance.
        best: dict[
            tuple[int, int],
            tuple[tuple[int, int, int, float], int, tuple[int, ...]],
        ] = {}
        total_gate_budget = max(0, int(maximum_gate_jumps))
        for index in range(1, count + 1):
            route = routes[(0, index)]
            route_score = score(route)
            budget_used = route.gate_budget_count
            if budget_used <= total_gate_budget:
                best[(1 << (index - 1), index)] = (route_score, budget_used, (index,))
        for mask in range(1, 1 << count):
            for last in range(1, count + 1):
                current = best.get((mask, last))
                if current is None:
                    continue
                for next_index in range(1, count + 1):
                    bit = 1 << (next_index - 1)
                    leg = routes.get((last, next_index))
                    if mask & bit or leg is None:
                        continue
                    leg_score = score(leg)
                    candidate_score = tuple(current[0][i] + leg_score[i] for i in range(4))
                    candidate_budget = current[1] + leg.gate_budget_count
                    if candidate_budget > total_gate_budget:
                        continue
                    candidate = (candidate_score, candidate_budget, current[2] + (next_index,))
                    key = (mask | bit, next_index)
                    existing = best.get(key)
                    if existing is None or (candidate[0], candidate[1]) < (existing[0], existing[1]):
                        best[key] = candidate
        complete_mask = (1 << count) - 1
        complete = [value for (mask, last), value in best.items() if mask == complete_mask and (not final_index or last == final_index)]
        if not complete:
            return None
        order = min(complete, key=lambda value: (value[0], value[1]))[2]
    else:
        remaining = set(range(1, count + 1))
        chosen: list[int] = []
        current = 0
        gates_used = 0
        total_gate_budget = max(0, int(maximum_gate_jumps))
        while remaining:
            candidate_indexes = (remaining - {final_index}) if final_index and len(remaining) > 1 else remaining
            options = [
                (score(routes[(current, index)]), index)
                for index in candidate_indexes
                if (current, index) in routes
                and gates_used + routes[(current, index)].gate_budget_count <= total_gate_budget
            ]
            if not options:
                return None
            _route_score, next_index = min(options)
            chosen.append(next_index)
            gates_used += routes[(current, next_index)].gate_budget_count
            remaining.remove(next_index)
            current = next_index
        order = tuple(chosen)

    combined_systems = [start]
    combined_steps: list[HybridStep] = []
    target_indexes: list[int] = []
    ordered_targets: list[str] = []
    current_index = 0
    for target_index in order:
        route = routes[(current_index, target_index)]
        combined_steps.extend(route.steps)
        combined_systems.extend(route.systems[1:])
        target_indexes.append(len(combined_systems) - 1)
        ordered_targets.append(nodes[target_index])
        current_index = target_index
    return HybridMultiStopRoute(
        tuple(ordered_targets),
        tuple(combined_systems),
        tuple(combined_steps),
        tuple(target_indexes),
        jump_profile_range_ly(profile_key, jump_drive_calibration),
    )
