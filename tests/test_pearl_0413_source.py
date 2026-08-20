from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_0414() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_black_ops_and_cyno_routes_share_one_send_action_but_keep_independent_outputs() -> None:
    main = source("app/main_window.py")
    assert "self.navigation_set_destination_button.clicked.connect(self.send_combined_ab_routes)" in main
    assert "self.navigation_send_route_button.clicked.connect(self.send_combined_recommended_routes)" in main
    assert "def _send_waypoint_routes" in main
    assert "def send_combined_ab_routes" in main
    assert "def send_combined_recommended_routes" in main
    assert "self.navigation_send_cyno_route_button.setVisible(False)" in main
    assert "self.navigation_send_cyno_plan_button.setVisible(False)" in main
    assert "def send_recommended_black_ops_waypoints" in main
    assert "def send_recommended_cyno_waypoints" in main
    assert "self.navigation_black_ops_route_label" in main
    assert "self.navigation_cyno_route_text" in main
    assert '"black_ops_route": list(route.systems)' in main
    assert '"cyno_route": list(cyno_support.systems)' in main


def test_cyno_support_and_pharolux_shortcut_logic_are_separate_from_jump_planner() -> None:
    navigation = source("app/navigation.py")
    main = source("app/main_window.py")
    assert "class CynoSupportRoute" in navigation
    assert "def plan_cyno_support_route" in navigation
    assert "def pharolux_support_options" in navigation
    assert 'if step.kind != "jump":' in navigation
    assert '"bridge_distance_ly"' in navigation
    assert "pharolux_support_options(" in main
    assert 'candidate["route_source"]' in main


def test_map_draws_black_ops_and_cyno_routes_independently() -> None:
    widget = source("app/map_tool/widget.py")
    assert "def _draw_cyno_route_payload" in widget
    assert 'QColor("#d18cff")' in widget
    assert "color_by_kind=True" in widget
    assert "self._draw_cyno_route_payload(" in widget


def test_context_menu_jump_range_simulations_have_accumulate_and_clear_controls() -> None:
    widget = source("app/map_tool/widget.py")
    translations = source("app/translations.py")
    assert "jumpRangeRequested = Signal(str, str)" in widget
    assert "jump_range_menu = menu.addMenu" in widget
    assert "def show_jump_range_simulation" in widget
    assert "self.accumulate_jump_ranges = QCheckBox()" in widget
    assert "self.clear_jump_ranges_button = QPushButton()" in widget
    assert "def clear_jump_range_simulations" in widget
    assert '"jump_range_simulations"' in widget
    assert '"map_jump_range_menu"' in translations
    assert '"map_accumulate_jump_ranges"' in translations
    assert '"map_clear_jump_ranges"' in translations


def test_pharolux_tooltip_describes_only_valid_pharolux_bridge_flow() -> None:
    widget = source("app/map_tool/widget.py")
    translations = source("app/translations.py")
    assert 'jump_from=str(entry.get("jump_from"' in widget
    assert 'light_years=f"{float(entry.get(\'bridge_distance_ly\'' in widget
    assert "Alternativa híbrida" in translations
    assert "O cyno só usa a bridge quando o destino é um Pharolux acessível" in translations
    assert "Roxo: o cyno viaja de forma independente" in translations


def test_release_documentation_describes_0414_route_semantics() -> None:
    readme = source("README.md")
    notes = source("PEARL_NOTES.md")
    changelog = source("CHANGELOG.md")
    assert "Combined route delivery and optional Pharolux routes" in readme
    assert "The cyno travels independently by gates/Ansiblex" in notes
    assert "## PEARL 0.5.6" in changelog
