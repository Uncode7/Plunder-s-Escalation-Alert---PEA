from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_official_identity_are_current() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert "PEARL" in source("README.md")


def test_route_panel_is_a_to_b_and_legacy_escalation_selector_is_hidden() -> None:
    main = source("app/main_window.py")
    assert "self.escalation_route_group = QGroupBox()" in main
    assert 'self.navigation_group.setTitle(self.tr("navigation_ab_group"))' in main
    assert 'self.escalation_route_group.setTitle(self.tr("navigation_escalation_group"))' in main
    assert "self.navigation_target_label.hide()" in main
    assert "self.navigation_target_combo.hide()" in main
    assert "self.navigation_calculate_temporary_button.hide()" in main
    assert 'self.navigation_origin_label.setText(self.tr("navigation_point_a_compact"))' in main
    assert 'self.navigation_temporary_label.setText(self.tr("navigation_point_b_compact"))' in main


def test_optional_final_escalation_and_gold_waypoints_exist() -> None:
    main = source("app/main_window.py")
    navigation = source("app/navigation.py")
    widget = source("app/map_tool/widget.py")
    assert "navigation_final_escalation_combo" in main
    assert "final_destination" in navigation
    assert "_draw_escalation_waypoints" in widget
    assert 'QBrush(QColor("#f5bf32"))' in widget


def test_hybrid_routes_default_off_and_zero_gates() -> None:
    main = source("app/main_window.py")
    assert 'self.config.get("route_jump_hybrid_use_ansiblex", False)' in main
    assert 'self.config.get("route_jump_hybrid_max_normal_gates", 0)' in main


def test_detached_map_keeps_controls_in_pearl_and_only_moves_view() -> None:
    main = source("app/main_window.py")
    detached = source("app/detached_map.py")
    assert "self.map_tool.view.setParent(window)" in main
    assert "window.set_map_widget(self.map_tool.view)" in main
    assert "DragAnchor" in detached
    assert "ResizeAnchor" in detached
    assert "WA_TranslucentBackground" in detached


def test_intel_hover_cross_highlighting_is_wired() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert "on_intel_history_hovered" in main
    assert "on_map_system_hovered" in main
    assert "_highlight_intel_rows" in main
    assert "systemHovered" in widget
    assert "highlight_system" in widget


def test_killfeed_is_silent_and_ten_minute_interval() -> None:
    main = source("app/main_window.py")
    killfeed = source("app/killfeed.py")
    assert "self.killfeed_timer.setInterval(600_000)" in main
    assert "QDesktopServices.openUrl" in main
    assert "zkillboard.com/kill" in killfeed
    assert "sound_manager.play" not in killfeed


def test_preview_eve_active_mode_hides_on_unrelated_foreground() -> None:
    preview = source("app/preview_tool.py")
    assert "context_visible" in preview
    assert 'self.settings.get("top_mode", "always")' in preview
    assert "global_visible and context_visible" in preview


def test_global_panels_are_compact_in_the_main_tab_bar_corner() -> None:
    main = source("app/main_window.py")
    assert "self.tabs_corner_widget = QWidget(self.tabs)" in main
    assert "for button in (self.esi_toggle_button, self.app_settings_toggle)" in main
    assert "self.tabs.setCornerWidget" in main
    assert 'root.insertWidget(2, self.app_settings_group)' in main
    assert "bottom_esi_toggle" not in main
    assert "performance_stall" in main


def test_timer_tab_and_activity_history_exist() -> None:
    main = source("app/main_window.py")
    timers = source("app/timers.py")
    assert "ActivityTimerWidget" in main
    assert 'self.tabs.addTab(self.timers_scroll, "")' in main
    assert "activity_timer_history" in timers


def test_intel_history_has_filters_classifications_and_persistent_hover() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert "intel_history_channel_filter" in main
    assert "intel_history_type_filter" in main
    for state in ('"trigger"', '"clear"', '"ignore"', '"always"'):
        assert state in main
    assert "QTimer.singleShot(1400" not in main
    assert "highlight_systems" in widget
    assert 'state in {"alert", "clear", "neutral"}' in widget


def test_killfeed_cache_dedup_and_standings_fallback_are_wired() -> None:
    main = source("app/main_window.py")
    killfeed = source("app/killfeed.py")
    esi = source("app/esi.py")
    assert "merge_loss_cache" in main
    assert "skip_killmail_ids" in main
    assert "killfeed_manual_blue_corporation_ids" in main
    assert "killfeed_manual_blue_alliance_ids" in main
    assert "positive_contact_ids" in main
    assert "character_contacts" in esi
    assert "corporation_contacts" in esi
    assert "alliance_contacts" in esi
    assert "deduplicate_losses" in killfeed


def test_detached_map_has_no_user_controls_and_keeps_transparent_scene() -> None:
    detached = source("app/detached_map.py")
    widget = source("app/map_tool/widget.py")
    assert "QPushButton" not in detached
    assert "QCheckBox" not in detached
    assert 'QWidget { background: transparent; }' in detached
    assert "view.viewport().setAttribute" in widget


def test_preview_foreground_hook_coalesces_native_switch_bursts() -> None:
    preview = source("app/preview_tool.py")
    assert "self.WINEVENT_OUTOFCONTEXT" in preview
    assert "structural_flags = self.WINEVENT_OUTOFCONTEXT | self.WINEVENT_SKIPOWNPROCESS" in preview
    assert "_confirm_foreground_change" in preview
    assert "self.foreground_refresh_timer.setInterval(30)" in preview
    assert "self.foreground_refresh_timer.start()" in preview
    assert "QTimer.singleShot(45" not in preview
    assert "WindowsApi.is_iconic(root)" in preview
    block = preview[preview.index("    def _top_context_active"):preview.index("    def _display_topmost")]
    assert "last_activated_hwnd" not in block
    assert "eve_roots" not in block


def test_timer_history_filter_is_present() -> None:
    timers = source("app/timers.py")
    assert "activity_timer_filter" in timers
    assert "escalation_type" in timers
    assert "apply_history_filter" in timers


def test_status_bar_contains_donation_button_and_version() -> None:
    main = source("app/main_window.py")
    assert "self.statusBar().addPermanentWidget(self.donate_button)" in main
    assert "self.statusBar().addPermanentWidget(self.version_label)" in main
    assert "self.donate_label.hide()" in main


def test_intel_hover_metadata_distinguishes_neutral_clear_from_alerts() -> None:
    main = source("app/main_window.py")
    assert "def _intel_row_metadata" in main
    assert 'event.get("map_state"' in main
    assert 'map_state in {"neutral", "clear"}' in main


def test_killfeed_persists_seen_ids_beyond_visible_cache() -> None:
    main = source("app/main_window.py")
    assert 'self.config.get("killfeed_seen_ids", {})' in main
    assert "previous_seen" in main
    assert "len(ordered_seen) >= 1000" in main


def test_route_mode_gate_only_and_first_run_prompt_are_wired() -> None:
    main = source("app/main_window.py")
    assert 'self.navigation_jump_profile_combo.addItem("", "gates")' in main
    assert 'self.config.get("navigation_jump_profile", "gates")' in main
    assert "def _ensure_navigation_mode_selected" in main
    assert "plan_gate_multi_stop_route" in main
    assert 'profile_key == "gates"' in main


def test_system_inputs_have_five_item_prefix_autocomplete() -> None:
    main = source("app/main_window.py")
    assert "QCompleter.CompletionMode.PopupCompletion" in main
    assert "Qt.MatchFlag.MatchStartsWith" in main
    assert "completer.setMaxVisibleItems(5)" in main
    assert "_accept_first_system_completion" in main
    assert "self.navigation_origin_combo = ClickOnlyComboBox()" in main


def test_escalation_route_requires_two_without_clearing_previous_plan() -> None:
    main = source("app/main_window.py")
    assert "def refresh_escalation_route_controls" in main
    assert "count >= 2" in main
    assert 'self.tr("navigation_need_two_escalations")' in main
    profile_block = main[main.index("    def on_jump_profile_changed"):main.index("    def map_set_ansiblex_endpoint")]
    assert "self.recommended_route_result = None" not in profile_block


def test_detached_map_is_small_autofit_and_handles_are_opt_in() -> None:
    main = source("app/main_window.py")
    detached = source("app/detached_map.py")
    widget = source("app/map_tool/widget.py")
    assert "self.setMinimumSize(135, 95)" in detached
    assert "self.anchor = DragAnchor(self)" in detached
    assert "detached_map_handles_visible" in main
    assert "ScrollBarAlwaysOff" in widget
    assert "self._detached_map_window.resized.connect(self.map_tool.fit_map)" in main


def test_external_ansiblex_lines_are_not_drawn_and_calibration_is_not_crushed() -> None:
    widget = source("app/map_tool/widget.py")
    assert "if start not in positions or end not in positions" in widget
    assert "row = index" in widget
    assert "calibration_layout.addWidget(label, row, 0)" in widget
    assert "self.calibration_group.setVisible(bool(visible))" in widget


def test_timer_tab_is_responsive_and_manually_resizable() -> None:
    timers = source("app/timers.py")
    assert "self.setMinimumSize(720, 620)" in timers
    assert 'self.main_splitter.setObjectName("activityTimerVerticalSplitter")' in timers
    assert "self.main_splitter.setChildrenCollapsible(False)" in timers
    assert "def set_responsive_scale" in timers
    assert "activity_timer_splitter_sizes" in timers
    assert "self.history_table.setMinimumHeight(90)" in timers


def test_hidden_escalation_selection_cannot_overwrite_ab_route() -> None:
    main = source("app/main_window.py")
    start = main.index("    def show_cached_navigation")
    end = main.index("    def send_set_destination", start)
    block = main[start:end]
    assert "temporary_route_result" in block
    assert "_selected_escalation" not in block
    assert "hidden legacy escalation selector" in block


def test_gate_only_mode_hides_jump_controls_and_keeps_planners_independent() -> None:
    main = source("app/main_window.py")
    translations = source("app/translations.py")
    start = main.index("    def _update_navigation_destination_character_visibility")
    end = main.index("    def _update_navigation_send_button_state", start)
    block = main[start:end]
    assert "self.navigation_destination_character_label.setVisible(not route_gates)" in block
    assert "self.fuel_ship_combo.setVisible(not route_gates)" in block
    assert "self.route_max_gates_combo.setVisible(not route_gates)" in block
    assert "self.ansiblex_max_gates_combo.setVisible(not escalation_gates)" in block
    assert "self.navigation_jump_settings_button.setVisible(not route_gates)" in block
    assert "self.escalation_jump_settings_button.setVisible(not escalation_gates)" in block
    assert 'self.tr("navigation_use_ansiblex_gates")' in block
    assert 'self.tr("navigation_jump_hybrid_option")' in block
    assert '"navigation_use_ansiblex_gates"' in translations
    assert '"navigation_route_use_hybrid"' in translations


def test_ui_measurement_export_and_persistent_splitters_exist() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    assert "self.layout_export_button = QToolButton()" in main
    assert "def collect_ui_measurements" in main
    assert "def export_ui_measurements" in main
    assert '"schema": "pearl-ui-measurements-v1"' in main
    assert 'self.map_routes_splitter.setObjectName("mapRoutesHorizontalSplitter")' in main
    assert 'self.map_workspace_splitter.setObjectName("mapWorkspaceHorizontalSplitter")' in main
    assert 'self.map_feeds_splitter.setObjectName("mapFeedsVerticalSplitter")' in main
    assert 'top_split.setObjectName("intelTopSplitter")' in main
    assert '"ui_splitter_sizes": {}' in config


def test_manual_origin_label_can_never_become_a_top_level_window() -> None:
    main = source("app/main_window.py")
    assert "self.navigation_manual_label = QLabel(self.navigation_group)" in main
    block = main[main.index("    def on_navigation_origin_changed"):main.index("    def _load_fuel_settings_for_origin") ]
    assert "self.navigation_manual_label.hide()" in block
    assert "self.navigation_manual_label.setVisible(manual)" not in block


def test_system_completion_never_inserts_while_typing() -> None:
    main = source("app/main_window.py")
    block = main[main.index("    @staticmethod\n    def _prime_system_completion"):main.index("    def _accept_first_system_completion") ]
    assert "completer.complete()" in block
    assert "setCurrentIndex" not in block
    assert "edit.setClearButtonEnabled(True)" in main


def test_map_panels_start_readable_and_are_drag_resizable() -> None:
    main = source("app/main_window.py")
    assert "navigation_panel.setMaximumWidth(405)" not in main
    assert "self.map_routes_splitter.setSizes([760, 340])" in main
    assert "self.map_workspace_splitter.setSizes([275, 1045])" in main
    assert "self.map_feeds_splitter.setSizes([300, 300])" in main
