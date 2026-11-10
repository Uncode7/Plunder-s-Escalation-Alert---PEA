from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_preview_multiselection_updates_only_touched_property() -> None:
    text = source("app/preview_tool.py")
    assert "def _save_selected_profile_values" in text
    assert "lock_size=bool(value)" in text
    assert "show_name=bool(value)" in text
    assert "cellDoubleClicked.connect(self._edit_client_hotkey_from_table)" in text
    assert "preview_hotkey_capture_prompt" in text


def test_watchdog_is_off_by_default_and_explained() -> None:
    text = source("app/preview_tool.py")
    assert '"watchdog_enabled": False' in text
    assert "preview_watchdog_default_v049_applied" in text
    assert "preview_watchdog_detail" in text


def test_detached_map_uses_native_windows_move_resize_without_resetting_options() -> None:
    detached = source("app/detached_map.py")
    preview = source("app/preview_tool.py")
    main = source("app/main_window.py")
    assert "self.anchor = DragAnchor(self)" in detached
    assert "self.resize_anchor = ResizeAnchor(self)" in detached
    assert "WM_NCLBUTTONDOWN" in preview
    assert "def relocate_detached_map" not in main
    reset = main.split("def reset_detached_map_geometry", 1)[1].split("def detach_map", 1)[0]
    assert "window.relocate(screen.availableGeometry(), preserve_size=True)" in reset


def test_active_client_focus_is_separate_from_route_origin() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    preview = source("app/preview_tool.py")
    assert "active_or_last_eve_character" in main
    assert "active_or_last_eve_character" in preview
    assert "def _focus_origin_system" not in widget
    assert "def focus_active_character_region" in widget


def test_esi_partial_authorization_remains_connected_and_reconnectable() -> None:
    esi = source("app/esi.py")
    main = source("app/main_window.py")
    assert "access_token_claims(access_token, client_id, ())" in esi
    assert "def reconnect_selected_esi_character" in main
    assert "esi_connection_status_label" in main
    assert "fetch_character_affiliations([character_id])" in main


def test_intel_filters_audio_and_stall_notifications_are_bounded() -> None:
    main = source("app/main_window.py")
    alerts = source("app/alerts.py")
    assert "_intel_channel_matches_pattern" in main
    assert "name.startswith(term + separator)" in main
    assert "self.intel_custom_sound_button.setEnabled(True)" in main
    assert 'SUPPORTED_AUDIO_EXTENSIONS = {".wav"}' in alerts
    assert "winsound.PlaySound" in alerts
    assert "QtMultimedia" not in source("PEARL.spec")
    assert "elapsed_ms >= 3000.0" in main


def test_hybrid_warning_is_emitted_after_a_route_uses_gates_or_ansiblex() -> None:
    main = source("app/main_window.py")
    assert "def _maybe_warn_hybrid_route_result" in main
    assert "self._maybe_warn_hybrid_route_result(payload)" in main
    assert "self._maybe_warn_hybrid_route_result(result)" in main
    sync = main.split("def _sync_route_jump_ansiblex", 1)[1].split("def _sync_escalation_jump_ansiblex", 1)[0]
    assert "show_toast" not in sync


def test_chatlog_discovery_uses_fast_filename_watch_without_full_rescan_per_append() -> None:
    workers = source("app/workers.py")
    assert "DIRECTORY_CHECK_SECONDS = 0.5" in workers
    assert "self._chatlog_file_names()" in workers
    assert "new_names = names - self._known_log_files" in workers
    assert "self._pending_log_files" in workers
    assert "discover_channels(self.chatlogs_dir, max_files=120)" in workers
