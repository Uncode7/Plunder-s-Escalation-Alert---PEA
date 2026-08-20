from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_054() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_cyno_game_route_uses_jump_ship_waypoints_not_logistics_tail() -> None:
    main = source("app/main_window.py")
    helper = main.split("def _game_cyno_waypoint_systems", 1)[1].split(
        "def _pharolux_route_suggestions", 1
    )[0]
    assert 'return result.get("black_ops_route", result.get("jump_route", []))' in helper
    assert main.count("self._game_cyno_waypoint_systems(") >= 4
    recommended = main.split("def send_combined_recommended_routes", 1)[1].split(
        "def send_recommended_black_ops_waypoints", 1
    )[0]
    recommended_cyno = main.split("def send_recommended_cyno_waypoints", 1)[1].split(
        "def send_recommended_waypoints", 1
    )[0]
    quick = main.split("def send_combined_ab_routes", 1)[1].split(
        "def send_black_ops_route", 1
    )[0]
    quick_cyno = main.split("def send_cyno_route", 1)[1].split(
        "def send_set_destination", 1
    )[0]
    for block in (recommended, recommended_cyno, quick, quick_cyno):
        assert 'result.get("cyno_route"' not in block
        assert "_game_cyno_waypoint_systems" in block


def test_all_pharolux_map_layer_is_scoped_to_selected_character() -> None:
    main = source("app/main_window.py")
    assert "def _map_pharolux_character_id" in main
    block = main.split("def _cached_pharolux_map_rows", 1)[1].split(
        "def refresh_cached_pharolux_background", 1
    )[0]
    assert "character_id = self._map_pharolux_character_id()" in block
    assert "self._cached_pharolux_rows(character_id)" in block
    assert "pharolux_global_cache" not in block
    assert 'row["character_id"] = character_id' in block


def test_animated_routes_have_synchronized_dark_outline() -> None:
    widget = source("app/map_tool/widget.py")
    assert '"outline_item": outline_item' in widget
    assert '"outline_pen": outline_pen' in widget
    assert "outline_pen.setDashOffset(dash_offset)" in widget
    assert "animated_pen.widthF() + max(2.4" in widget
    assert "outline_item.setZValue(z_value - 0.03)" in widget


def test_active_escalation_timer_can_be_edited_by_double_click() -> None:
    main = source("app/main_window.py")
    assert "self.my_escalations_table.cellDoubleClicked.connect(" in main
    assert "def edit_active_escalation_timer" in main
    assert 'stored["timer_basis"] = "manual_remaining_time"' in main
    assert 'remaining_item.setData(Qt.ItemDataRole.UserRole, entry_id)' in main
    assert 'if str(entry.get("timer_basis", "") or "").strip()' in main
    translations = source("app/translations.py")
    assert '"edit_escalation_timer_confirm"' in translations
    assert '"edit_escalation_timer_tooltip"' in translations
