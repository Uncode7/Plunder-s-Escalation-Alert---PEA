from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_version_and_network_identity_are_061():
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_ab_cached_refresh_does_not_hide_fuel_before_redrawing():
    main = source("app/main_window.py")
    block = main.split("def show_cached_navigation", 1)[1].split("def _current_ab_route_result", 1)[0]
    before_missing_case = block.split("if result is None:", 1)[0]
    assert "_show_temporary_fuel_result(None)" not in before_missing_case
    assert "display_navigation_result(result)" in block


def test_location_refresh_does_not_force_hidden_map_redraws():
    main = source("app/main_window.py")
    block = main.split("def _apply_buffered_location_ui", 1)[1].split("def on_locations_refreshed", 1)[0]
    assert "_is_map_surface_visible()" in block
    assert "sync_dynamic_state(force=False)" in block
    assert "refresh_esi_location_labels" in block
    assert "sync_dynamic_state(force=True)" not in block
    widgets = main.split("def refresh_esi_character_widgets", 1)[1].split("def _navigation_target_text", 1)[0]
    preserve = widgets.split("if preserve_navigation_display:", 1)[1].split("else:", 1)[0]
    assert "self._loading_navigation_ui = True" in preserve
    assert "self._load_fuel_settings_for_origin()" in preserve


def test_map_tab_switch_uses_signature_based_refresh():
    main = source("app/main_window.py")
    block = main.split("def on_main_tab_changed", 1)[1].split("def on_preview_top_setting_changed", 1)[0]
    assert "sync_dynamic_state(force=False)" in block
    assert "sync_dynamic_state(force=True)" not in block


def test_teamwork_summary_prioritizes_member_name_and_drops_pending_loot_column():
    widget = source("app/teamwork_widget.py")
    assert "self.summary_table = QTableWidget(0, 6)" in widget
    assert "self.summary_table.setColumnWidth(0, 220)" in widget
    header = widget.split("self.summary_table.setHorizontalHeaderLabels([", 1)[1].split("])", 1)[0]
    assert 'self.tr("teamwork_minimum_loot_share")' not in header
    assert 'self.tr("teamwork_minimum_result")' in header


def test_teamwork_history_can_import_clear_and_keeps_monthly_archives():
    widget = source("app/teamwork_widget.py")
    ledger = source("app/teamwork_ledger.py")
    paths = source("app/app_paths.py")
    assert "def import_history" in widget
    assert "def clear_history" in widget
    assert "def import_json" in ledger
    assert "def clear_history" in ledger
    assert "_update_monthly_archives" in ledger
    assert "teamwork_monthly" in paths


def test_native_window_callbacks_are_queued_and_topmost_is_not_reapplied_each_tab():
    preview = source("app/preview_tool.py")
    main = source("app/main_window.py")
    assert "Qt.ConnectionType.QueuedConnection" in preview
    assert "WINEVENT_SKIPOWNPROCESS" in preview
    topmost = main.split("def _update_preview_host_topmost", 1)[1].split("def _is_map_surface_visible", 1)[0]
    assert "self._preview_host_topmost_state is enabled" in topmost
    assert "WindowsApi.set_topmost" in topmost


def test_crash_diagnostics_are_installed_and_exported_with_ui_measurements():
    boot = source("main.py")
    diagnostics = source("app/crash_diagnostics.py")
    main = source("app/main_window.py")
    paths = source("app/app_paths.py")
    assert "install_crash_diagnostics()" in boot
    assert "faulthandler.enable" in diagnostics
    assert "qInstallMessageHandler" in diagnostics
    assert "crash_log_path" in paths
    assert '"crash_log_tail": self._crash_log_tail()' in main
    assert 'runtime_marker("main_tab_changed"' in main or '"main_tab_changed"' in main
