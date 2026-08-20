from __future__ import annotations

import json
from pathlib import Path

from app.fuel import FALLBACK_JUMP_SHIPS
from app.navigation import (
    HybridStep,
    distance_ly,
    pharolux_support_options,
    plan_cyno_support_route,
)

ROOT = Path(__file__).resolve().parents[1]
LY = 9_460_000_000_000_000.0


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _details(names: list[str]) -> dict[str, dict[str, object]]:
    return {
        name: {
            "id": 30_000_001 + index,
            "security": -0.2,
            "region": "Test",
            "position": [index * 0.5 * LY, 0.0, 0.0],
        }
        for index, name in enumerate(names)
    }


def test_version_and_network_identity_are_053() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_clearing_map_routes_suppresses_cached_esi_route_overlay() -> None:
    main = source("app/main_window.py")
    assert 'self._explicit_map_route_source = "cleared"' in main
    assert "allow_cached_esi_routes = (" in main
    assert 'self._explicit_map_route_source in {"", "esi"}' in main
    assert "and not current_jump" in main
    assert "and not escalation_plan" in main
    assert 'self._pharolux_route_suggestions() if has_active_route else []' in main


def test_pharolux_distance_setting_is_independent_for_ab_and_escalations() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    translations = source("app/translations.py")
    assert '"route_pharolux_waypoint_distance": 2' in config
    assert '"escalation_pharolux_waypoint_distance": 2' in config
    assert "self.route_pharolux_distance_combo" in main
    assert "self.escalation_pharolux_distance_combo" in main
    assert "range(0, 21)" in main
    assert '"pharolux_waypoint_distance"' in translations


def test_jump_ship_capabilities_match_cyno_transport_roles() -> None:
    assert FALLBACK_JUMP_SHIPS["Panther"].bridge_capable is True
    assert FALLBACK_JUMP_SHIPS["Panther"].conduit_capable is True
    assert FALLBACK_JUMP_SHIPS["Archon"].bridge_capable is False
    assert FALLBACK_JUMP_SHIPS["Archon"].conduit_capable is True
    assert FALLBACK_JUMP_SHIPS["Avatar"].bridge_capable is True
    assert FALLBACK_JUMP_SHIPS["Avatar"].conduit_capable is False
    assert FALLBACK_JUMP_SHIPS["Revelation"].bridge_capable is False
    assert FALLBACK_JUMP_SHIPS["Revelation"].conduit_capable is False


def test_cyno_planner_uses_pharolux_per_leg_only_when_it_reduces_steps() -> None:
    names = ["A", "B", "C", "D", "E", "F", "G", "X", "Y", "M", "N"]
    details = _details(names)
    graph = {
        "A": ["X"],
        "X": ["A", "Y"],
        "Y": ["X", "D"],
        "B": ["C"],
        "C": ["B", "D"],
        "D": ["Y", "C", "M"],
        "M": ["D", "N"],
        "N": ["M", "G"],
        "E": [],
        "F": ["G"],
        "G": ["F", "N"],
    }
    steps = [
        HybridStep("A", "D", "jump", 2.0),
        HybridStep("D", "G", "jump", 2.0),
    ]
    beacons = [
        {"structure_id": 101, "system_id": details["B"]["id"], "system": "B", "name": "First"},
        {"structure_id": 102, "system_id": details["F"]["id"], "system": "F", "name": "Second"},
    ]
    route = plan_cyno_support_route(
        graph,
        [],
        "A",
        steps,
        system_details=details,
        pharolux_beacons=beacons,
        maximum_range_ly=8.0,
        use_pharolux=True,
        allow_pharolux_bridge=True,
        nearby_step_limit=2,
    )
    assert route.available is True
    # A→D is three normal gates and also three steps via the first bridge, so
    # the free gate path wins the tie. D→G is three gates but only two steps
    # through the second Pharolux, so that bridge is still worthwhile.
    assert route.bridge_count == 1
    assert [step.kind for step in route.steps] == ["gate", "gate", "gate", "bridge", "gate"]
    assert route.systems == ("A", "X", "Y", "D", "F", "G")


def test_tenerifis_t6gy_pharolux_over_8ly_is_rejected_for_black_ops() -> None:
    systems = json.loads((ROOT / "data/pearl_map_data.json").read_text(encoding="utf-8"))["systems"]
    details = {
        name: {
            "id": row["id"],
            "security": row["security"],
            "region": row["region"],
            "position": row["position"],
        }
        for name, row in systems.items()
    }
    graph = {name: [str(value).upper() for value in row.get("jumps", [])] for name, row in systems.items()}
    actual_distance = float(distance_ly(details, "0VK-43", "T6GY-Y") or 0.0)
    # This reproduces the EVE client display (~8.013 LY). An 8.0 LY Black Ops
    # must never receive this Pharolux as a valid bridge destination.
    assert 8.0130 < actual_distance < 8.0131
    assert actual_distance > 8.0

    jump = HybridStep(
        "0VK-43",
        "3Q1T-O",
        "jump",
        float(distance_ly(details, "0VK-43", "3Q1T-O") or 0.0),
    )
    beacon = [{
        "structure_id": 35840,
        "system_id": systems["T6GY-Y"]["id"],
        "system": "T6GY-Y",
        "name": "T6GY-Y Pharolux",
    }]
    options = pharolux_support_options(
        details,
        graph,
        [],
        [jump],
        beacon,
        maximum_range_ly=8.0,
        use_ansiblex=False,
        nearby_step_limit=2,
    )
    assert options == []

    route = plan_cyno_support_route(
        graph,
        [],
        "0VK-43",
        [jump],
        use_ansiblex=False,
        system_details=details,
        pharolux_beacons=beacon,
        maximum_range_ly=8.0,
        use_pharolux=True,
        allow_pharolux_bridge=True,
        nearby_step_limit=2,
    )
    assert route.available is True
    assert route.bridge_count == 0
    assert route.systems[0] == "0VK-43"
    assert route.systems[-1] == "3Q1T-O"
    assert "T6GY-Y" not in route.systems
