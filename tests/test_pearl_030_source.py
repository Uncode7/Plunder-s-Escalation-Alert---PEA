from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_map_route_payload_keeps_independent_layers() -> None:
    text = source("app/main_window.py")
    assert '"escalation_plan": escalation_plan' in text
    assert '"current_jump": current_jump' in text
    assert '"gate_routes":' in text
    assert '"ansiblex_links":' in text
    assert 'source": "selected_escalation"' not in text


def test_calibration_defaults_are_the_confirmed_values() -> None:
    text = source("app/map_tool/widget.py")
    expected = {
        '"system_radius": 8.0',
        '"system_font": 11.0',
        '"system_label_x": 10.0',
        '"system_label_y": -10.0',
        '"region_radius": 36.0',
        '"region_font": 20.5',
        '"region_label_x": -53.0',
        '"region_label_y": -21.0',
        '"gate_width": 1.8',
        '"marker_scale": 1.0',
        '"label_min_zoom": 0.0',
    }
    for value in expected:
        assert value in text


def test_ansiblex_defaults_and_esi_scopes_are_safe() -> None:
    main = source("app/main_window.py")
    settings = source("app/esi_settings.py")
    esi = source("app/esi.py")
    assert 'self.config.get("route_jump_hybrid_max_normal_gates", 0)' in main
    assert 'self.config.get("route_jump_hybrid_use_ansiblex", False)' in main
    assert 'esi-search.search_structures.v1' in settings
    assert 'esi-universe.read_structures.v1' in settings
    assert '(OPTIONAL_STRUCTURE_SEARCH_SCOPE,)' in esi
    assert '(OPTIONAL_STRUCTURE_INFO_SCOPE,)' in esi
    assert "@property\n    @property" not in esi


def test_destination_routes_use_ansiblex_aware_gate_planner() -> None:
    text = source("app/main_window.py")
    assert text.count("plan_gate_route_with_ansiblex(") >= 4
    assert '"map_character_gate_routes"' in text
    assert '"gate_steps"' in text


def test_official_jump_profiles_match_smt_ranges() -> None:
    text = source("app/navigation.py")
    for label, maximum in (
        ("super_titan", "6.0"),
        ("carrier_dread_fax", "7.0"),
        ("command_carrier", "7.5"),
        ("black_ops", "8.0"),
        ("jump_freighter_rorqual", "10.0"),
    ):
        assert f'"{label}"' in text
        assert maximum in text


def test_route_legend_has_independent_visibility_controls() -> None:
    text = source("app/map_tool/widget.py")
    assert "self.route_plan_checkbox" in text
    assert "self.route_current_checkbox" in text
    assert "self.route_ansiblex_checkbox" in text
    assert "self._route_gate_visibility" in text
    assert '"route_visibility"' in text
