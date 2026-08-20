from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def test_0810_version_identity() -> None:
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



def test_0810_migrates_shared_origin_once_into_independent_escalation_origin(tmp_path: Path) -> None:
    import json
    from app.config import ConfigStore

    path = tmp_path / "config.json"
    path.write_text(json.dumps({"navigation_origin": "character:123456"}), encoding="utf-8")
    config = ConfigStore(path)
    assert config.get("escalation_origin_character_id") == 123456
    config.set("navigation_origin", "character:999999")
    config.load()
    assert config.get("escalation_origin_character_id") == 123456

def test_ab_and_escalation_planners_have_independent_origin_characters() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    transfer = source("app/transfer.py")
    assert '"escalation_origin_character_id": None' in config
    assert '"escalation_origin_character_id"' in transfer
    assert "self.escalation_origin_character_combo = ClickOnlyComboBox()" in main
    escalation_helper = main.split("def _escalation_black_ops_character", 1)[1].split("def _escalation_cyno_character", 1)[0]
    assert "self._escalation_origin_character_id()" in escalation_helper
    assert "self._navigation_origin_character_id()" not in escalation_helper
    calculator = main.split("def calculate_recommended_route", 1)[1].split("def on_recommended_route_calculated", 1)[0]
    assert "jump_origin = self._escalation_origin_system()" in calculator
    assert "origin_character_id = self._escalation_origin_character_id()" in calculator

def test_manual_ab_origin_can_send_only_the_registered_cyno_route() -> None:
    main = source("app/main_window.py")
    state = main.split("def _update_navigation_send_button_state", 1)[1].split("def refresh_escalation_route_controls", 1)[0]
    assert "route_manual_cyno_only = route_needs_cyno and not route_primary_ready" in state
    assert "route_primary_ready or route_manual_cyno_only" in state
    sender = main.split("def send_combined_ab_routes", 1)[1].split("def send_black_ops_route", 1)[0]
    assert "requests: list[tuple[dict[str, object] | None, object, str]] = []" in sender
    assert "if primary_character is not None:" in sender
    assert "self._route_cyno_character()" in sender

def test_preview_foreground_refresh_is_coalesced_without_changing_legacy_activation() -> None:
    preview = source("app/preview_tool.py")
    assert "self.foreground_refresh_timer.setInterval(30)" in preview
    confirm = preview.split("def _confirm_foreground_change", 1)[1].split("def activate_client", 1)[0]
    assert "self.foreground_refresh_timer.start()" in confirm
    assert "update_active_states(force=True)" not in confirm
    activation = preview.split("def activate_client", 1)[1].split("def _top_context_active", 1)[0]
    assert "Preview foreground activation took" in activation
    assert "QTimer.singleShot(16" not in activation
    native = preview.split("def activate_window", 1)[1].split("def minimize_window", 1)[0]
    assert "AttachThreadInput(current_thread, foreground_thread, True)" in native
    assert "user32.SetForegroundWindow(target)" in native

def test_preview_skips_redundant_topmost_overlay_work_on_foreground_switches() -> None:
    preview = source("app/preview_tool.py")
    topmost = preview.split("def set_topmost_state", 1)[1].split("def set_active", 1)[0]
    assert "changed = force or self._topmost_state is None or value != self._topmost_state" in topmost
    assert "if not changed:" in topmost
    assert "return" in topmost
    active = preview.split("def update_active_states", 1)[1].split("def watchdog", 1)[0]
    assert "display._update_name_overlay()" not in active
    assert "Preview foreground-state refresh took" in active
