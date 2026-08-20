from pathlib import Path

from app.ansiblex import (
    AnsiblexLink,
    merge_ansiblex_links,
    remove_links_for_system,
    temporarily_disable_links_for_system,
)
from app.fuel import estimate_jump_fuel, jump_ship_catalog, ships_for_profile
from app.transfer import PORTABLE_SETTING_KEYS


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identities_are_044() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_full_esi_authorization_is_requested() -> None:
    settings = source("app/esi_settings.py")
    for scope in (
        "esi-location.read_location.v1",
        "esi-ui.write_waypoint.v1",
        "esi-mail.read_mail.v1",
        "esi-mail.send_mail.v1",
        "esi-characters.read_contacts.v1",
        "esi-corporations.read_contacts.v1",
        "esi-alliances.read_contacts.v1",
        "esi-search.search_structures.v1",
        "esi-universe.read_structures.v1",
    ):
        assert scope in settings
    assert "+ CONTACT_ESI_SCOPES" in settings
    assert "+ OPTIONAL_STRUCTURE_ESI_SCOPES" in settings


def test_jump_catalog_contains_all_principal_classes() -> None:
    catalog = jump_ship_catalog()
    for name in (
        "Redeemer",
        "Archon",
        "Revelation",
        "Apostle",
        "Aeon",
        "Avatar",
        "Ark",
        "Rorqual",
        "Salvation",
        "Simurgh",
        "Gaia",
        "Ymir",
    ):
        assert name in catalog
    assert any(ship.name == "Archon" for ship in ships_for_profile("carrier_dread_fax"))
    assert any(ship.name == "Avatar" for ship in ships_for_profile("super_titan"))
    assert any(ship.name == "Ark" for ship in ships_for_profile("jump_freighter_rorqual"))
    assert any(ship.name == "Salvation" for ship in ships_for_profile("command_carrier"))
    assert catalog["Archon"].consumption_per_ly == 3000.0
    assert catalog["Ark"].consumption_per_ly == 8800.0
    assert catalog["Rorqual"].consumption_per_ly == 4000.0
    assert catalog["Salvation"].consumption_per_ly == 7500.0


def test_generic_capital_fuel_estimate_uses_sde_or_manual_consumption() -> None:
    archon = jump_ship_catalog()["Archon"]
    estimate = estimate_jump_fuel(
        [2.0, 3.0],
        archon,
        jump_fuel_conservation_level=5,
        isotope_price=600.0,
        consumption_per_ly_override=1000.0,
    )
    assert estimate.total_light_years == 5.0
    assert estimate.jump_units == 2500
    assert estimate.estimated_cost_isk == 1_500_000.0
    carrier_conduit = estimate_jump_fuel([1.0], archon, 5, passenger_count=1)
    assert carrier_conduit.jump_units == 1500
    assert carrier_conduit.conduit_units == 3000


def test_ansiblex_pair_is_unique_bidirectional_and_manual_wins() -> None:
    links = merge_ansiblex_links(
        [
            AnsiblexLink("auto-ab", "A", "B", source="esi"),
            AnsiblexLink("auto-ac", "A", "C", source="esi"),
        ],
        [AnsiblexLink("manual-ac", "A", "C", source="manual")],
    )
    assert len(links) == 1
    assert links[0].id == "manual-ac"
    assert {links[0].from_system, links[0].to_system} == {"A", "C"}


def test_ansiblex_remove_both_ends_and_temporary_disable() -> None:
    link = AnsiblexLink("pair", "UALX-3", "IL-H0A")
    disabled = temporarily_disable_links_for_system([link], "IL-H0A", now=1000.0)
    assert disabled[0].disabled_until == 1000.0 + 24 * 60 * 60
    assert remove_links_for_system(disabled, "UALX-3") == []


def test_route_panels_are_stargate_first_and_advanced_settings_are_separate() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    translations = source("app/translations.py")
    assert '"navigation_jump_profile": "gates"' in config
    assert '"escalation_jump_profile": "gates"' in config
    assert 'self.navigation_jump_profile_combo.addItem("", "gates")' in main
    assert 'self.escalation_jump_profile_combo.addItem("", "gates")' in main
    assert "self.route_jump_settings_dialog = QDialog(self)" in main
    assert "self.escalation_jump_settings_dialog = QDialog(self)" in main
    assert "self.navigation_jump_settings_button.setVisible(not route_gates)" in main
    assert "self.escalation_jump_settings_button.setVisible(not escalation_gates)" in main
    assert '"navigation_route_mode_gates": "Stargates"' in translations
    assert '"navigation_ab_group": "Planejador de Rotas/Jumps"' in translations


def test_planners_keep_independent_ship_cyno_skill_and_hybrid_state() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    for key in (
        "navigation_jump_ship",
        "navigation_jdc_level",
        "navigation_jump_fuel_conservation_level",
        "navigation_destination_character_id",
        "route_navigation_use_ansiblex",
        "route_navigation_max_normal_gates",
        "escalation_jump_ship",
        "escalation_jdc_level",
        "escalation_jump_fuel_conservation_level",
        "escalation_destination_character_id",
        "escalation_navigation_use_ansiblex",
        "escalation_navigation_max_normal_gates",
    ):
        assert f'"{key}"' in config
        assert f'"{key}"' in main


def test_navigation_page_is_vertical_only_and_controls_may_shrink() -> None:
    main = source("app/main_window.py")
    assert "def _configure_navigation_panel_responsiveness" in main
    assert "navigation_scroll.setHorizontalScrollBarPolicy" in main
    assert "Qt.ScrollBarPolicy.ScrollBarAlwaysOff" in main
    assert "QSizePolicy.Policy.Ignored" in main


def test_selected_system_actions_are_context_menu_only() -> None:
    widget = source("app/map_tool/widget.py")
    assert "self.selection_toggle.hide()" in widget
    assert "self.selection_group.hide()" in widget
    assert "map_ansiblex_disable_24h" in widget
    assert "map_ansiblex_remove_here" in widget


def test_intel_is_one_hour_two_column_wrapped_feed_with_full_tooltips() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert "self.intel_history_table = QTableWidget(0, 2)" in main
    assert "cutoff = time.time() - 3600.0" in main
    assert "self.intel_history_table.resizeRowToContents(row)" in main
    assert "max(28, min(76, self.intel_history_table.rowHeight(row)))" in main
    assert "Qt.TextElideMode.ElideNone" in main
    assert "self.intel_history_table.scrollToBottom" in main
    assert '"trigger": QColor("#ff6666")' in main
    assert "item.setToolTip(full_tooltip)" in main
    assert 'header = " · ".join(value for value in (stamp, channel, author) if value)' in widget
    assert 'intel_event.get("message"' in widget


def test_killfeed_standings_refreshes_selected_character_and_colors_rows() -> None:
    main = source("app/main_window.py")
    assert "self._contacts_authorization_character_id" in main
    assert "QTimer.singleShot(0, self.refresh_blue_contacts)" in main
    assert 'QColor("#d9ecff") if all_blue else QColor("#fff0f1")' in main
    assert 'QColor("#15334a") if all_blue else QColor("#4a2026")' in main
    assert "blue_corporations.add(corporation_id)" in main
    assert "blue_alliances.add(alliance_id)" in main


def test_export_measurements_includes_logs_timers_and_stall_samples() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert '"ui_stall_samples": list(self._ui_stall_samples)' in main
    assert '"active_timers": [' in main
    assert '"log_path": str(log_path())' in main
    assert '"log_tail": self._application_log_tail()' in main
    assert "self.refresh_timer.setInterval(90_000 if self._lite_mode else 30_000)" in widget


def test_route_settings_survive_escalation_transfer() -> None:
    for key in (
        "navigation_jump_profile",
        "navigation_jump_ship",
        "navigation_fuel_consumption_overrides",
        "route_navigation_use_ansiblex",
        "route_navigation_max_normal_gates",
        "escalation_jump_profile",
        "escalation_jump_ship",
        "escalation_navigation_use_ansiblex",
        "escalation_navigation_max_normal_gates",
    ):
        assert key in PORTABLE_SETTING_KEYS
