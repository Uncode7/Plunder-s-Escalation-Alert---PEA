from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_047() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_detached_map_uses_native_move_resize_and_preserves_options() -> None:
    detached = source("app/detached_map.py")
    main = source("app/main_window.py")
    assert "self.anchor = DragAnchor(self)" in detached
    assert "self.resize_anchor = ResizeAnchor(self)" in detached
    assert "def relocate(self, available: QRect, *, preserve_size: bool = True)" in detached
    assert "window.relocate(screen.availableGeometry(), preserve_size=True)" in main
    assert "def reset_detached_map_geometry" in main


def test_map_toolbar_and_dynamic_active_client_follow_are_in_top_row() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert "map_window_controls.addWidget(self.map_tool.toolbar_widget, 1)" in main
    assert "self.map_follow_active_button" in main
    assert "def _on_preview_foreground_changed" in main
    assert "def focus_active_character_region" in widget
    assert "self.search_edit.setMaximumWidth(180)" in widget


def test_zero_sized_feed_and_panel_splitters_are_repaired_when_opened() -> None:
    main = source("app/main_window.py")
    assert "def _ensure_map_splitter_visibility" in main
    assert "workspace_sizes[0] < 210" in main
    assert "route_sizes[1] < 250" in main
    assert "min(feed_sizes or [0]) < 90" in main


def test_killfeed_is_three_columns_with_time_embedded_in_system_and_color_only_state() -> None:
    main = source("app/main_window.py")
    assert "self.killfeed_table = QTableWidget(0, 3)" in main
    assert 'f"{stamp}-{system}"' in main
    assert 'QColor("#15334a") if all_blue else QColor("#4a2026")' in main
    assert 'self.tr("map_kill_alliance")' in main
    assert "if column == 1:" in main


def test_demo_content_is_disabled_and_existing_configs_are_migrated() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    timers = source("app/timers.py")
    assert '"ui_demo_placeholders": False' in config
    assert 'self.data["ui_demo_placeholders"] = False' in config
    assert "self._demo_ui = False" in main
    assert "self._demo_ui = False" in timers


def test_explicit_planner_route_has_priority_over_periodic_esi_routes() -> None:
    main = source("app/main_window.py")
    assert "self._explicit_map_route_source" in main
    assert "allow_cached_esi_routes = (" in main
    assert 'self._explicit_map_route_source in {"", "esi"}' in main
    assert "and not current_jump" in main
    assert "and not escalation_plan" in main
    assert 'self._explicit_map_route_source = "cleared"' in main
    assert '"temporary"\n            if str(result.get("entry_id", "")).startswith' in main
    assert 'else "planner"' in main
    assert "def on_destination_sent" not in main


def test_timer_buttons_are_below_clock_and_filter_ignores_wheel() -> None:
    timers = source("app/timers.py")
    assert "class NoWheelComboBox" in timers
    assert "event.ignore()" in timers
    assert "self.filter_combo = NoWheelComboBox()" in timers
    assert "clock_panel_layout.addLayout(actions)" in timers
    assert "form.addWidget(clock_panel, 0, 3, 4, 1)" in timers


def test_market_monitoring_owns_monitor_controls_and_chats_tab_is_not_added() -> None:
    main = source("app/main_window.py")
    assert "self.monitor_config_page = self._build_monitor_tab()" in main
    assert "header.addWidget(self.start_button)" in main
    assert "header.addWidget(self.monitor_settings_button)" in main
    assert "self.planner_tabs.addTab(self.monitor_config_page" not in main
    assert "self.planner_tabs.setCurrentIndex(3)" in main


def test_active_escalations_show_five_rows_and_mail_actions_stay_on_manual_row() -> None:
    main = source("app/main_window.py")
    assert "self.my_escalations_table.setMinimumHeight(430)" in main
    assert "manual_settings_root.addWidget(self.mail_sync_group)" in main
    assert "manual_layout.insertWidget(manual_layout.count() - 1, self.mail_sync_send_button)" in main
    assert "manual_layout.insertWidget(manual_layout.count() - 1, self.mail_sync_load_button)" in main


def test_periodic_full_chatlog_scan_and_foreground_poll_are_less_aggressive() -> None:
    workers = source("app/workers.py")
    preview = source("app/preview_tool.py")
    assert "DIRECTORY_FORCE_DISCOVERY_SECONDS = 600.0" in workers
    assert "self.focus_timer.setInterval(1_000 if self._lite_mode else 500)" in preview
