from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identities_are_046() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_map_toolbar_is_one_compact_row_above_the_workspace() -> None:
    main = source("app/main_window.py")
    assert "map_window_controls.setContentsMargins(0, 0, 0, 0)" in main
    assert "map_window_controls.addWidget(self.map_feeds_toggle_button)" in main
    assert "map_window_controls.addWidget(self.map_detach_button)" in main
    assert "map_window_controls.addWidget(self.map_panels_toggle_button)" in main
    assert "map_routes_layout.addWidget(self.map_workspace_splitter, 1)" in main
    assert "self.map_route_context_label.hide()" in main


def test_detached_map_has_recovery_settings_and_safe_shutdown() -> None:
    main = source("app/main_window.py")
    detached = source("app/detached_map.py")
    assert "self.map_display_settings_dialog = QDialog(None)" in main
    assert "window.relocate(screen.availableGeometry(), preserve_size=True)" in main
    assert "topmost = bool(not self._map_attached)" in main
    assert 'window.setProperty("pearlShuttingDown", True)' in main
    assert "window.blockSignals(True)" in main
    assert 'self.property("pearlShuttingDown")' in detached
    assert "event.accept()" in detached


def test_market_monitor_and_chat_settings_are_reorganized() -> None:
    main = source("app/main_window.py")
    translations = source("app/translations.py")
    assert "self.monitor_settings_dialog = QDialog(self)" in main
    assert "self.monitor_settings_button.clicked.connect(self.show_monitor_settings)" in main
    assert "self.history_table = QTableWidget(0, 4)" in main
    assert '"planner_monitored_chats": "Chats monitorados"' in translations
    assert '"planner_regions_filters": "Regiões e filtros"' in translations


def test_active_escalation_add_and_transfer_controls_are_compact() -> None:
    main = source("app/main_window.py")
    assert "self.manual_escalation_settings_dialog = QDialog(self)" in main
    assert "manual_layout.addWidget(self.manual_escalation_locations_edit, 1)" in main
    assert "layout.addLayout(bulk_controls)" in main
    assert "self.my_escalations_table.setMinimumHeight(430)" in main
    assert "self.mail_sync_target_edit = QLineEdit()" in main
    assert "self.esi_client.resolve_character_id(target_name)" in main
    assert "expected_sender_id=None" in main


def test_preview_has_manual_hotswap_order_and_external_window_label() -> None:
    preview = source("app/preview_tool.py")
    translations = source("app/translations.py")
    assert '"cycle_order": 0' in preview
    assert "self.hotswap_table = QTableWidget(0, 2)" in preview
    assert "order_spin.setRange(0, 999)" in preview
    assert "profile[\"cycle_order\"] = max(0, int(value))" in preview
    assert "def _ordered_candidates" in preview
    assert '"preview_add_selected_window": "➕ Adicionar janela externa"' in translations


def test_timer_clock_occupies_right_hand_column() -> None:
    timers = source("app/timers.py")
    assert "form.addWidget(clock_panel, 0, 3, 4, 1)" in timers
    assert "form.setColumnStretch(3, 3)" in timers
    assert "clock_panel_layout.addLayout(actions)" in timers
