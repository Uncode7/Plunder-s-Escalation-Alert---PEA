from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


def _clean_system(value: object) -> str:
    return str(value or "").strip().upper()


def normalized_steps(raw_steps: object) -> list[dict[str, object]]:
    if not isinstance(raw_steps, (list, tuple)):
        return []
    cleaned: list[dict[str, object]] = []
    for raw in raw_steps:
        if not isinstance(raw, dict):
            continue
        start = _clean_system(raw.get("from"))
        end = _clean_system(raw.get("to"))
        if not start or not end:
            continue
        step = dict(raw)
        step["from"] = start
        step["to"] = end
        step["kind"] = str(raw.get("kind", "jump") or "jump").strip().casefold()
        cleaned.append(step)
    return cleaned


def systems_from_steps(raw_steps: object) -> list[str]:
    """Return the exact continuous system chain represented by *raw_steps*.

    An empty list means the step chain is absent or discontinuous.  This is
    intentionally strict: PEARL must never silently turn disconnected visual
    segments into EVE waypoints.
    """

    steps = normalized_steps(raw_steps)
    if not steps:
        return []
    systems = [_clean_system(steps[0].get("from"))]
    for step in steps:
        start = _clean_system(step.get("from"))
        end = _clean_system(step.get("to"))
        if not start or not end or systems[-1] != start:
            return []
        systems.append(end)
    return systems


def normalized_systems(raw_systems: object) -> list[str]:
    if not isinstance(raw_systems, (list, tuple)):
        return []
    return [value for value in (_clean_system(item) for item in raw_systems) if value]


def jump_destinations(raw_steps: object) -> list[str]:
    return [
        _clean_system(step.get("to"))
        for step in normalized_steps(raw_steps)
        if str(step.get("kind", "")).casefold() == "jump" and _clean_system(step.get("to"))
    ]


@dataclass(frozen=True)
class RouteIntegrityReport:
    black_ops_systems: tuple[str, ...]
    cyno_systems: tuple[str, ...]
    cyno_light_waypoints: tuple[str, ...]
    issues: tuple[str, ...]


def audit_route_payload(payload: dict[str, object]) -> RouteIntegrityReport:
    black_steps = payload.get("black_ops_steps", payload.get("steps", []))
    cyno_steps = payload.get("cyno_steps", payload.get("gate_steps", []))

    black_from_steps = systems_from_steps(black_steps)
    black_declared = normalized_systems(
        payload.get("black_ops_route", payload.get("jump_route", payload.get("route_systems", [])))
    )
    black_systems = black_from_steps or black_declared

    cyno_from_steps = systems_from_steps(cyno_steps)
    cyno_declared = normalized_systems(
        payload.get("cyno_route", payload.get("gate_route", []))
    )
    cyno_systems = cyno_from_steps or cyno_declared

    issues: list[str] = []
    if black_from_steps and black_declared and black_from_steps != black_declared:
        issues.append("black-ops-systems-vs-steps")
    if cyno_from_steps and cyno_declared and cyno_from_steps != cyno_declared:
        issues.append("cyno-systems-vs-steps")
    if normalized_steps(black_steps) and not black_from_steps:
        issues.append("black-ops-discontinuous-steps")
    if normalized_steps(cyno_steps) and not cyno_from_steps:
        issues.append("cyno-discontinuous-steps")

    return RouteIntegrityReport(
        black_ops_systems=tuple(black_systems),
        cyno_systems=tuple(cyno_systems),
        cyno_light_waypoints=tuple(jump_destinations(black_steps)),
        issues=tuple(issues),
    )


def normalize_route_payload(payload: dict[str, object]) -> tuple[dict[str, object], RouteIntegrityReport]:
    """Make every PEARL route consumer use the same canonical chains.

    The step list is the authoritative representation because it is what the
    map animates and what the textual route panel renders.  When that chain is
    continuous, all redundant system-list fields are repaired to match it.
    """

    normalized = dict(payload)
    report = audit_route_payload(normalized)

    if report.black_ops_systems:
        black = list(report.black_ops_systems)
        normalized["black_ops_route"] = black
        normalized["jump_route"] = black
        if "route_systems" in normalized or str(normalized.get("source", "")) == "recommended_escalation_plan":
            normalized["route_systems"] = black

    if report.cyno_systems:
        cyno = list(report.cyno_systems)
        normalized["cyno_route"] = cyno
        normalized["gate_route"] = cyno

    return normalized, report
