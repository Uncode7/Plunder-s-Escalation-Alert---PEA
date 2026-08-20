from __future__ import annotations

from pathlib import Path

from app.map_tool.static_markers import ice_systems, jove_observatory_systems
from app.navigation import plan_hybrid_jump_route, plan_hybrid_multi_stop_route

ROOT = Path(__file__).resolve().parents[1]
LY = 9_460_000_000_000_000.0


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def system(system_id: int, x_ly: float, region: str) -> dict[str, object]:
    return {
        "id": system_id,
        "region": region,
        "position": [x_ly * LY, 0.0, 0.0],
        "security": -0.5,
    }


def test_090_version_identity() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_regional_gate_can_bridge_regions_without_spending_normal_gate_budget() -> None:
    systems = {
        "A": system(30000001, 0.0, "Alpha"),
        "B": system(30000002, 100.0, "Beta"),
        "C": system(30000003, 104.0, "Beta"),
    }
    stargates = {"A": ["B"], "B": ["A"]}

    assert plan_hybrid_jump_route(
        systems, stargates, [], "A", "C",
        profile_key="black_ops", jump_drive_calibration=5,
        maximum_gate_jumps=0, use_ansiblex=False,
    ) is None

    route = plan_hybrid_jump_route(
        systems, stargates, [], "A", "C",
        profile_key="black_ops", jump_drive_calibration=5,
        maximum_gate_jumps=0, use_ansiblex=False,
        allow_regional_gates=True,
    )
    assert route is not None
    assert route.systems == ("A", "B", "C")
    assert [step.kind for step in route.steps] == ["gate", "jump"]
    assert route.gate_count == 1
    assert route.gate_budget_count == 0
    assert route.jump_count == 1


def test_same_region_gate_is_not_free_when_only_regional_gates_are_enabled() -> None:
    systems = {
        "A": system(30000011, 0.0, "Alpha"),
        "B": system(30000012, 100.0, "Alpha"),
        "C": system(30000013, 104.0, "Alpha"),
    }
    stargates = {"A": ["B"], "B": ["A"]}
    route = plan_hybrid_jump_route(
        systems, stargates, [], "A", "C",
        profile_key="black_ops", jump_drive_calibration=5,
        maximum_gate_jumps=0, use_ansiblex=False,
        allow_regional_gates=True,
    )
    assert route is None


def test_regional_gate_flag_propagates_to_multi_stop_routes() -> None:
    systems = {
        "A": system(30000021, 0.0, "Alpha"),
        "B": system(30000022, 100.0, "Beta"),
        "C": system(30000023, 104.0, "Beta"),
        "D": system(30000024, 108.0, "Beta"),
    }
    stargates = {"A": ["B"], "B": ["A"]}
    route = plan_hybrid_multi_stop_route(
        systems, stargates, [], "A", ["C", "D"],
        profile_key="black_ops", jump_drive_calibration=5,
        maximum_gate_jumps=0, use_ansiblex=False,
        allow_regional_gates=True,
    )
    assert route is not None
    assert route.gate_count >= 1
    # The plan succeeds with maximum_gate_jumps=0, proving the regional
    # crossing did not consume the ordinary-gate budget.
    assert set(route.targets) == {"C", "D"}


def test_regional_gate_options_are_separate_for_ab_and_suggested_routes() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    assert '"route_jump_hybrid_use_regional_gates": False' in config
    assert '"escalation_jump_hybrid_use_regional_gates": False' in config
    assert "self.route_regional_gates_checkbox = QCheckBox()" in main
    assert "self.escalation_regional_gates_checkbox = QCheckBox()" in main
    assert "allow_regional_gates=route_use_regional_gates" in main
    assert "allow_regional_gates=use_regional_gates" in main


def test_static_map_marker_datasets_are_packaged_and_readable() -> None:
    ice = ice_systems()
    jove = jove_observatory_systems()
    assert len(ice) == 777
    assert len(jove) == 1032
    assert "IGE-RI" in ice
    assert "NAGUTON" in ice
    assert "0-4VQL" in jove
    spec = source("PEARL.spec")
    assert "('data', 'data')" in spec


def test_map_draws_observatory_and_ice_markers_with_tooltips() -> None:
    widget = source("app/map_tool/widget.py")
    assert "jove_observatory_systems()" in widget
    assert "ice_systems()" in widget
    assert 'self.scene.addSimpleText(\n                    "⌬"' in widget
    assert 'self.scene.addSimpleText(\n                    "❄"' in widget
    assert 'self.text("map_jove_observatory_tooltip")' in widget
    assert 'self.text("map_ice_system_tooltip")' in widget


def test_industrial_works_shell_exists_beside_pathfinder() -> None:
    main = source("app/main_window.py")
    assert "self.pathfinder_tab_index = 5" in main
    assert "self.industrial_works_tab_index = 6" in main
    assert "self.industrial_tabs = QTabWidget()" in main
    assert "self.industrial_mining_page = IndustryMiningWidget(" in main
    assert "self.industrial_production_page = IndustryProductionWidget(" in main
    assert 'self.tabs.setTabText(6, self.tr("tab_industrial_works"))' in main
    assert 'self.industrial_tabs.setTabText(0, self.tr("industrial_mining"))' in main
    assert 'self.industrial_tabs.setTabText(1, self.tr("industrial_production"))' in main


def test_090_translation_overlay_has_all_supported_languages_and_keys() -> None:
    from app.translations_090 import OVERRIDES

    languages = {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    assert set(OVERRIDES) == languages
    expected = set(OVERRIDES["en"])
    assert expected == {
        "tab_industrial_works",
        "industrial_mining",
        "industrial_production",
        "navigation_regional_gates_option",
        "navigation_regional_gates_tooltip",
        "map_jove_observatory_tooltip",
        "map_ice_system_tooltip",
        "map_overlay_help_tooltip",
        "navigation_route_mode_tip_title",
        "navigation_route_mode_tip_body",
        "navigation_route_mode_tip_dont_show",
        "navigation_route_mode_tip_option",
        "navigation_route_mode_tip_option_tooltip",
    }
    for language in languages:
        assert set(OVERRIDES[language]) == expected


<<<<<<< HEAD
def test_map_help_overlay_is_fixed_in_main_toolbar_and_not_detached() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'self.map_help_button = QToolButton()' in widget
    assert 'toolbar.addWidget(self.map_help_button)' in widget
    assert 'self._map_help_button = QToolButton(self.viewport())' not in widget
    assert 'self.map_help_button.setText("?")' in widget
    assert 'self.text("map_overlay_help_tooltip")' in widget
    assert 'self.text("map_tactical_adjustments_tip")' in widget
    assert '_position_map_help_button' not in widget
    # Detached mode reparents only the graphics view; toolbar help stays in PEARL.
=======
def test_map_help_overlay_is_inside_the_viewport_and_survives_detach() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'self._map_help_button = QToolButton(self.viewport())' in widget
    assert 'self._map_help_button.setText("?")' in widget
    assert 'self.view.set_help_tooltip(self.text("map_overlay_help_tooltip"))' in widget
    assert 'self._position_map_help_button()' in widget
    # Detached mode reparents the same live view, so a viewport child follows it.
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert 'The live view is the only widget reparented into the detached host.' in widget


def test_optional_route_helpers_default_off_for_both_planners() -> None:
    config = source("app/config.py")
    for key in (
        "route_gate_use_ansiblex",
        "escalation_gate_use_ansiblex",
        "route_jump_hybrid_use_ansiblex",
        "escalation_jump_hybrid_use_ansiblex",
        "route_jump_hybrid_use_regional_gates",
        "escalation_jump_hybrid_use_regional_gates",
        "route_use_pharolux",
        "escalation_use_pharolux",
    ):
        assert f'"{key}": False' in config
    assert '"route_jump_hybrid_max_normal_gates": 0' in config
    assert '"escalation_jump_hybrid_max_normal_gates": 0' in config


def test_first_route_travel_mode_tip_is_configurable_and_shared() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    assert '"route_mode_tip_enabled": True' in config
    assert '"route_mode_tip_seen": False' in config
    assert "def _maybe_show_route_mode_tip" in main
    assert 'self.tr("navigation_route_mode_tip_dont_show")' in main
    assert "self.route_mode_tip_checkbox = QCheckBox()" in main
    assert "self.escalation_route_mode_tip_checkbox = QCheckBox()" in main
    assert main.count("self._maybe_show_route_mode_tip()") >= 2
