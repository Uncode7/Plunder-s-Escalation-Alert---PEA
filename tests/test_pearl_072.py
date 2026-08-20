from __future__ import annotations

from pathlib import Path

from app.navigation import (
    is_highsec_system,
    jump_ship_can_enter_highsec,
    plan_gate_route_with_ansiblex,
    plan_hybrid_jump_route,
)

ROOT = Path(__file__).resolve().parents[1]
LY = 9_460_000_000_000_000.0


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def details(name: str, system_id: int, x_ly: float, security: float) -> tuple[str, dict[str, object]]:
    return name, {
        "id": system_id,
        "region": "Test",
        "position": [x_ly * LY, 0.0, 0.0],
        "security": security,
    }


def test_072_version_identity() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_routes_are_transient_by_default_but_can_be_persisted() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    assert '"route_persist_on_close": False' in config
    assert 'self.config.data["map_escalation_plan"] = {}' in main
    assert 'self.config.data["map_character_gate_routes"] = {}' in main
    assert 'self.config.data["map_current_route"] = {}' in main
    assert "self.route_persist_checkbox = QCheckBox()" in main
    assert "on_route_persistence_toggled" in main
    assert "navigation_keep_routes_on_close" in main


def test_ab_long_route_options_use_separate_rows_and_tooltips() -> None:
    main = source("app/main_window.py")
    assert "route_layout.addLayout(route_ansiblex_row, 3, 0, 1, 2)" in main
    assert "route_layout.addLayout(route_thera_row, 4, 0, 1, 2)" in main
    assert "route_layout.addLayout(route_pathfinder_row, 5, 0, 1, 2)" in main
    assert "navigation_use_ansiblex_gates_tooltip" in main
    assert "navigation_use_thera_turnur_tooltip" in main
    assert "navigation_use_pathfinder_wormholes_tooltip" in main
    assert "setting_checkbox.setToolTip(setting_checkbox.text())" in main


def test_pathfinder_direct_wormholes_can_form_gate_route_shortcut() -> None:
    graph = {
        "A": ["B"],
        "B": ["A", "C"],
        "C": ["B", "D"],
        "D": ["C"],
    }
    rows = [
        {"source": "A", "target": "J100001", "status": "active"},
        {"source": "J100001", "target": "D", "status": "active"},
    ]
    normal = plan_gate_route_with_ansiblex(graph, (), "A", "D", None, False)
    shortcut = plan_gate_route_with_ansiblex(
        graph,
        (),
        "A",
        "D",
        None,
        False,
        wormhole_connections=rows,
        use_wormholes=True,
    )
    assert normal is not None and shortcut is not None
    assert normal.gate_count == 3
    assert shortcut.systems == ("A", "J100001", "D")
    assert [step.kind for step in shortcut.steps] == ["wormhole", "wormhole"]


def test_teamwork_is_inside_planner_before_regions_and_filters() -> None:
    main = source("app/main_window.py")
    assert 'self.planner_tabs.insertTab(2, self.teamwork_tool, "")' in main
    assert "self.teamwork_planner_tab_index = 2" in main
    assert "self.regions_filters_planner_tab_index = 3" in main
    assert 'self.tabs.addTab(self.teamwork_tool, "")' not in main
    assert "on_planner_tab_changed" in main


def test_thera_turnur_volume_reuses_intel_danger_master() -> None:
    main = source("app/main_window.py")
    assert "def wormhole_alert_volume(self) -> float:" in main
    block = main[main.index("def wormhole_alert_volume"):main.index("def refresh_wormhole_connections")]
    assert "return self.intel_alert_volume()" in block
    assert "wormhole_volume_slider" not in main
    assert "wormhole_alert_volume_uses_danger" in main


def test_lite_mode_is_persistent_and_reduces_active_polling() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    map_widget = source("app/map_tool/widget.py")
    preview = source("app/preview_tool.py")
    pathfinder = source("app/pathfinder_widget.py")
    assert '"lite_mode": False' in config
    assert "self.lite_mode_checkbox.toggled.connect(self.on_lite_mode_toggled)" in main
    assert "interval_ms=2_000 if self._lite_mode else 750" in main
    assert "60_000 if self._lite_mode else 30_000" in main
    assert "45_000 if self._lite_mode else 10_000" in main
    assert "self.animation_timer.stop()" in map_widget
    assert "90_000 if self._lite_mode else 30_000" in preview
    assert "1_000 if self._lite_mode else 500" in preview
    assert "15_000 if self._lite_mode else 5_000" in pathfinder
    assert "app.exit(72)" in main


def test_webview_failure_is_isolated_from_main_pearl_process() -> None:
    main = source("main.py")
    helper = source("app/pathfinder_webview.py")
    widget = source("app/pathfinder_widget.py")
    assert "run_webview_probe_child" in main
    assert "subprocess.run(webview_probe_command()" in helper
    assert '"timeout": timeout' in helper
    assert "QT_WEBVIEW_PLUGIN" not in main
    assert "WEBVIEW_PROBE_FILE" not in helper
    assert "checked_at" not in helper
    # Native WebView2 construction remains lazy and only happens after the tab probe.
    constructor = widget[widget.index("def __init__"):widget.index("def _start_backend_probe")]
    assert "QtWebView2Widget(" not in constructor
    assert "view = QtWebView2Widget(" in widget


def test_highsec_entry_rules_match_supported_ship_classes() -> None:
    systems = dict([
        details("LOW0", 30000001, 0.0, -0.5),
        details("LOW1", 30000002, 7.0, -0.2),
        details("HIGH1", 30000003, 14.0, 0.5),
        details("HIGH2", 30000004, 15.0, 0.9),
    ])
    assert is_highsec_system(systems, "HIGH1")
    assert not is_highsec_system(systems, "LOW1")
    assert jump_ship_can_enter_highsec("black_ops", "Redeemer")
    assert jump_ship_can_enter_highsec("jump_freighter_rorqual", "Ark")
    assert not jump_ship_can_enter_highsec("jump_freighter_rorqual", "Rorqual")
    assert not jump_ship_can_enter_highsec("carrier_dread_fax", "Revelation")
    assert not jump_ship_can_enter_highsec("super_titan", "Avatar")


def test_blackops_highsec_destination_uses_gate_only_tail_without_spending_optional_budget() -> None:
    systems = dict([
        details("LOW0", 30000001, 0.0, -0.5),
        details("LOW1", 30000002, 7.0, -0.2),
        details("HIGH1", 30000003, 14.0, 0.5),
        details("HIGH2", 30000004, 15.0, 0.9),
    ])
    graph = {
        "LOW1": ["HIGH1"],
        "HIGH1": ["LOW1", "HIGH2"],
        "HIGH2": ["HIGH1"],
    }
    route = plan_hybrid_jump_route(
        systems,
        graph,
        (),
        "LOW0",
        "HIGH2",
        "black_ops",
        5,
        0,
        None,
        False,
        allow_highsec_gate_tail=True,
    )
    assert route is not None
    assert [step.kind for step in route.steps] == ["jump", "gate", "gate"]
    assert route.gate_count == 2
    assert route.gate_budget_count == 0
    assert [step.to_system for step in route.steps if step.kind == "jump"] == ["LOW1"]


def test_blackops_can_jump_out_of_highsec_to_lowsec_cyno() -> None:
    systems = dict([
        details("HIGH", 30000001, 0.0, 0.9),
        details("LOW", 30000002, 7.0, -0.2),
    ])
    route = plan_hybrid_jump_route(
        systems, {}, (), "HIGH", "LOW", "black_ops", 5, 0, None, False
    )
    assert route is not None
    assert len(route.steps) == 1
    assert route.steps[0].kind == "jump"
    assert route.steps[0].to_system == "LOW"


def test_highsec_cyno_waypoint_export_uses_only_jump_steps() -> None:
    main = source("app/main_window.py")
    block = main[main.index("def _game_cyno_waypoint_systems"):main.index("def _pharolux_route_suggestions")]
    # 0.8.0 centralizes the filter in route_integrity.jump_destinations so the
    # map, text panels and ESI exporter all share the same primary-step chain.
    assert "report.cyno_light_waypoints" in block
    integrity = source("app/route_integrity.py")
    assert 'str(step.get("kind", "")).casefold() == "jump"' in integrity
    assert '_clean_system(step.get("to"))' in integrity
    assert "navigation_highsec_capital_blocked" in main
