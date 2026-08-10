from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_detached_map_has_wide_windows_owned_move_anchor() -> None:
    detached = source("app/detached_map.py")
    assert 'translator("map_detached_move")' in detached
    assert "WindowsApi.begin_window_move" in detached
    assert "native.startSystemMove" in detached
    assert "anchor_width = max(160, min(360, available_width))" in detached


def test_pharolux_discovery_uses_type_id_and_retries_empty_cache() -> None:
    ansiblex = source("app/ansiblex.py")
    main = source("app/main_window.py")
    assert "PHAROLUX_TYPE_ID = 35840" in ansiblex
    assert 'int(info.get("type_id", 0) or 0) != PHAROLUX_TYPE_ID' in main
    assert 'terms = ["Pharolux", "Cyno Beacon", *priority_systems]' in main
    assert "if not isinstance(rows, list) or not rows:" in main


def test_map_draws_animated_pharolux_route_branches_and_bridge_hover() -> None:
    widget = source("app/map_tool/widget.py")
    translations = source("app/translations.py")
    assert "def _draw_pharolux_route_suggestions" not in widget
    assert "def _draw_route_layers" in widget
    assert 'QColor("#28d7ff")' in widget
    assert 'tooltip = self.text("map_cyno_bridge_tooltip"' in widget
    assert 'self.text("map_cyno_bridge_tooltip"' in widget
    assert '"map_cyno_bridge_tooltip"' in translations


def test_jump_route_send_always_includes_cyno_waypoints() -> None:
    main = source("app/main_window.py")
    assert 'route_needs_cyno = self._navigation_profile_key() != "gates"' in main
    assert 'plan_needs_cyno = self._escalation_profile_key() != "gates"' in main
    recommended = main.split("def send_combined_recommended_routes", 1)[1].split("def send_recommended_black_ops_waypoints", 1)[0]
    quick = main.split("def send_combined_ab_routes", 1)[1].split("def send_black_ops_route", 1)[0]
    assert 'if profile != "gates":' in recommended
    assert 'if profile != "gates":' in quick


def test_remove_all_resets_every_fuel_bookkeeping_bucket() -> None:
    main = source("app/main_window.py")
    block = main.split("def _reset_all_fuel_expenses", 1)[1].split("@staticmethod", 1)[0]
    assert 'self.config.data["additional_expense_events"] = []' in block
    assert 'self.config.data["navigation_pending_fuel_expenses"] = []' in block
    assert 'self.config.data["navigation_recorded_fuel_event_ids"] = []' in block
    assert 'self.config.data["navigation_covered_fuel_segments"] = []' in block
    assert "self._reset_all_fuel_expenses(save=False)" in block
