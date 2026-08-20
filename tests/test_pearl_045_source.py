from pathlib import Path

from app.config import ConfigStore
from app.fuel import DEFAULT_ISOTOPE_PRICES, jump_ship_catalog, ships_for_profile
from app.transfer import PORTABLE_SETTING_KEYS


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identities_are_045() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_new_install_is_stargate_first_and_jump_hybrid_off(tmp_path: Path) -> None:
    config = ConfigStore(tmp_path / "config.json")
    assert config.get("navigation_jump_profile") == "gates"
    assert config.get("escalation_jump_profile") == "gates"
    assert config.get("route_gate_use_ansiblex") is False
    assert config.get("escalation_gate_use_ansiblex") is False
    assert config.get("route_jump_hybrid_use_ansiblex") is False
    assert config.get("escalation_jump_hybrid_use_ansiblex") is False
    assert config.get("route_jump_hybrid_max_normal_gates") == 0
    assert config.get("escalation_jump_hybrid_max_normal_gates") == 0


def test_isotope_prices_default_to_850_and_are_shared_by_faction() -> None:
    assert set(DEFAULT_ISOTOPE_PRICES.values()) == {850.0}
    catalog = jump_ship_catalog()
    # Gallente hulls from different ship classes share Oxygen Isotopes.
    assert catalog["Thanatos"].isotope_type_id == catalog["Ninazu"].isotope_type_id
    assert catalog["Thanatos"].isotope_type_id == catalog["Sin"].isotope_type_id
    # Every principal class must expose its real hull list, not only Black Ops.
    assert len(ships_for_profile("carrier_dread_fax")) >= 12
    assert len(ships_for_profile("command_carrier")) >= 4
    assert len(ships_for_profile("super_titan")) >= 8
    assert len(ships_for_profile("jump_freighter_rorqual")) >= 5


def test_fuel_dialog_keeps_summary_but_hides_duplicate_pending_actions() -> None:
    main = source("app/main_window.py")
    assert "self.fuel_pending_label" in main
    assert "self.fuel_queue_current_button.hide()" in main
    assert "self.fuel_commit_pending_button.hide()" in main
    assert "self.fuel_clear_pending_button.hide()" in main
    assert "self.fuel_consumption_edit.setReadOnly(True)" in main
    assert "self.escalation_consumption_edit.setReadOnly(True)" in main
    assert "self._store_ship_consumption(ship, self.fuel_consumption_edit)" not in main


def test_detached_map_is_unowned_and_restores_saved_geometry() -> None:
    detached = source("app/detached_map.py")
    main = source("app/main_window.py")
    assert "super().__init__(None)" in detached
    assert "geometryChanged = Signal()" in detached
    assert 'self.config.set("detached_map_geometry", encoded)' in main
    assert "window.restoreGeometry" in main
    assert "reset_detached_map_geometry" in main
    assert 'self.tr("map_attach")' in main


def test_map_has_gold_1010_context_actions_and_active_character_route() -> None:
    widget = source("app/map_tool/widget.py")
    main = source("app/main_window.py")
    assert "marketOfferActionRequested = Signal(str, str, str)" in widget
    assert "map_market_offers_menu" in widget
    assert "map_market_acquire" in widget
    assert "map_market_unavailable" in widget
    assert 'gold = QColor("#f5bf32")' in widget
    assert "self._context_active_character_id" in widget
    assert "destination_menu.setDefaultAction(active_action)" in widget
    assert "handle_map_market_offer_action" in main


def test_compact_feeds_and_white_map_clear_state() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert "self.map_feeds_splitter.setHandleWidth(1)" in main
    assert 'QToolButton#compactGearButton' in main
    assert 'max-width: 14px' in main
    assert '"clear": QColor("#75d4ff")' in main
    assert 'color = QColor("#ffffff")' in widget
    assert 'edge_color = QColor("#ffffff")' in widget
    assert "self.intel_history_table.resizeRowToContents(row)" in main
    assert "self.intel_history_table.scrollToBottom" in main


def test_intel_patterns_are_multiline_saved_automatically() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    assert '"intel_channel_patterns": ["int", "intel"]' in config
    assert "self.intel_channel_patterns_edit = QTextEdit()" in main
    assert "self.intel_channel_patterns_edit.textChanged.connect" in main
    assert "def _on_intel_channel_patterns_changed" in main
    assert 'self.config.set("intel_channel_patterns", values)' in main


def test_route_settings_use_independent_gate_and_jump_keys() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    for key in (
        "route_gate_use_ansiblex",
        "route_jump_hybrid_use_ansiblex",
        "route_jump_hybrid_max_normal_gates",
        "escalation_gate_use_ansiblex",
        "escalation_jump_hybrid_use_ansiblex",
        "escalation_jump_hybrid_max_normal_gates",
    ):
        assert f'"{key}"' in main
        assert f'"{key}"' in config
        assert key in PORTABLE_SETTING_KEYS
    assert "navigation_hybrid_enabled_warning" in main
    assert "self.show_toast" in main


def test_map_controls_are_in_gear_dialog_and_toggles_flank_map() -> None:
    main = source("app/main_window.py")
    assert "self.map_display_settings_dialog = QDialog(None)" in main
    assert "self.map_reset_detached_button" in main
    assert "map_window_controls.addWidget(self.map_feeds_toggle_button)" in main
    assert "map_routes_layout.addWidget(self.map_workspace_splitter, 1)" in main
    assert "map_window_controls.addWidget(self.map_panels_toggle_button)" in main
    assert "self.map_route_context_label.hide()" in main


def test_long_route_buttons_use_smaller_wrapped_caption() -> None:
    main = source("app/main_window.py")
    assert "def _set_compact_long_button" in main
    assert "base_size * 0.70" in main
    assert "self.navigation_temporary_add_fuel_button" in main
    assert "self.navigation_send_route_button" in main
    assert "self.navigation_clear_recommended_button" in main
