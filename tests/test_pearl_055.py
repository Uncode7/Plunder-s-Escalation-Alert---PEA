from pathlib import Path

from app.config import ConfigStore
from app.navigation import plan_gate_multi_stop_route, plan_hybrid_multi_stop_route


ROOT = Path(__file__).resolve().parents[1]
LY = 9_460_000_000_000_000.0


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def details(name: str, system_id: int, x_ly: float) -> tuple[str, dict[str, object]]:
    return name, {
        "id": system_id,
        "region": "Tenerifis",
        "position": [x_ly * LY, 0.0, 0.0],
        "security": -0.5,
    }


def test_release_version_and_user_agents_are_056() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert "## PEARL 0.5.6" in source("CHANGELOG.md")


def test_startup_route_access_is_safe_before_controls_exist() -> None:
    main = source("app/main_window.py")
    assert 'getattr(self, "navigation_jump_profile_combo", None)' in main
    assert 'getattr(self, "escalation_jump_profile_combo", None)' in main
    assert 'getattr(self, "navigation_destination_character_combo", None)' in main
    assert 'getattr(self, "navigation_origin_combo", None)' in main
    assert 'getattr(self, "escalation_destination_character_combo", None)' in main
    assert 'combo = getattr(self, combo_name, None)' in main


def test_optional_travel_helpers_start_off_and_user_choice_persists(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    config = ConfigStore(path)
    keys = (
        "route_gate_use_ansiblex",
        "escalation_gate_use_ansiblex",
        "route_jump_hybrid_use_ansiblex",
        "escalation_jump_hybrid_use_ansiblex",
        "route_use_pharolux",
        "escalation_use_pharolux",
    )
    assert all(config.get(key) is False for key in keys)
    config.set("route_use_pharolux", True)
    config.set("route_gate_use_ansiblex", True)
    reloaded = ConfigStore(path)
    assert reloaded.get("route_use_pharolux") is True
    assert reloaded.get("route_gate_use_ansiblex") is True


def test_gate_multi_stop_can_preserve_expiration_priority_order() -> None:
    graph = {
        "START": ["A"],
        "A": ["START", "B"],
        "B": ["A", "C"],
        "C": ["B"],
    }
    route = plan_gate_multi_stop_route(
        graph, [], "START", ["C", "A"], preserve_order=True
    )
    assert route is not None
    assert route.targets == ("C", "A")
    assert route.target_route_indexes == (3, 5)


def test_hybrid_multi_stop_can_preserve_expiration_priority_order() -> None:
    systems = dict(
        [
            details("START", 30000001, 0.0),
            details("A", 30000002, 1.0),
            details("B", 30000003, 2.0),
            details("C", 30000004, 3.0),
        ]
    )
    route = plan_hybrid_multi_stop_route(
        systems,
        {},
        [],
        "START",
        ["C", "A"],
        maximum_gate_jumps=0,
        use_ansiblex=False,
        preserve_order=True,
    )
    assert route is not None
    assert route.targets == ("C", "A")


def test_route_and_escalation_features_are_wired() -> None:
    main = source("app/main_window.py")
    map_widget = source("app/map_tool/widget.py")
    assert "def _current_recommended_route_payload" in main
    assert "for_delivery: bool = False" in main
    assert "for_delivery=True" in main
    assert '"show_full_escalation_route": False' in source("app/config.py")
    assert "def _maybe_advance_sequential_route" in main
    assert "def _manual_system_time_pairs" in main
    assert "def reset_fuel_investments" in main
    assert "def reset_fuel_consumption_override" in main
    assert "def complete_escalation_with_profit" in main
    assert "completeEscalationRequested = Signal(str)" in map_widget
    assert 'QColor("#22e6ff")' in map_widget
    assert '18.0 if kind == "bridge"' in map_widget
    assert "self.view.isVisible()" in map_widget
    assert "def _apply_buffered_location_ui" in main
    assert "self.location_ui_buffer_timer.start()" in main
    assert "duplicate animated branches" in map_widget
