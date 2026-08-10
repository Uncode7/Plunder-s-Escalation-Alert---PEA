from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_ab_black_ops_and_cyno_panels_do_not_overlap() -> None:
    main = source("app/main_window.py")
    assert "route_layout.addWidget(self.navigation_route_text, 10, 0, 1, 2)" in main
    assert "route_layout.addWidget(self.navigation_cyno_route_text, 12, 0, 1, 2)" in main
    assert "route_layout.addLayout(temporary_fuel_row, 13, 0, 1, 2)" in main
    assert "route_layout.addWidget(self.navigation_cyno_route_text, 10, 0, 1, 2)" not in main


def test_route_payload_is_normalized_before_map_display_and_delivery() -> None:
    main = source("app/main_window.py")
    assert "def _normalize_planner_route_payload" in main
    assert 'context="A-B calculated"' in main
    assert 'context="recommended calculated"' in main
    assert 'context="map current route"' in main
    assert 'context="A-B delivery"' in main
    assert 'context="recommended payload"' in main
    assert "normalize_route_payload(result)" in main


def test_cyno_sender_keeps_the_first_actual_jump_waypoint() -> None:
    main = source("app/main_window.py")
    block = main.split("def _game_cyno_waypoint_systems", 1)[1].split(
        "def _pharolux_route_suggestions", 1
    )[0]
    assert "report.cyno_light_waypoints" in block
    assert 'result.get("cyno_origin", result.get("jump_origin", ""))' in block
    assert "return ([origin] if origin else [jump_waypoints[0]]) + jump_waypoints" in block


def test_map_and_black_ops_panel_use_primary_steps_not_cyno_steps() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    display = main.split("def display_navigation_result", 1)[1].split(
        "def _show_temporary_fuel_result", 1
    )[0]
    assert "self._format_hybrid_steps_html(result, highlight)" in display
    assert "self._format_cyno_route_html(result, highlight)" in display
    assert 'raw_steps = payload.get("cyno_steps", payload.get("gate_steps", []))' in widget
    assert "self._draw_route_payload(" in widget
