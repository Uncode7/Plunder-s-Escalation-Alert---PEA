from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]

def test_104_version_identity_and_esi_scope_contract() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    scopes = source("PEARL-ESI-SCOPES.md")
    assert "**Total de scopes autenticados atualmente:** 14" in scopes

def test_104_foreground_activation_fails_fast_without_blocking_zorder() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def activate_window(", "def minimize_window")
    assert "user32.BringWindowToTop(" not in block
    assert "user32.SetFocus(" in block
<<<<<<< HEAD
    assert 'timed("set_foreground", lambda: user32.SetForegroundWindow(target))' in block
    assert 'timed("set_active", lambda: user32.SetActiveWindow(target))' in block
    assert 'timed("set_focus", lambda: user32.SetFocus(preferred_focus))' in block
    attach = block.index("AttachThreadInput(current_thread, foreground_thread, True)")
    foreground = block.index('timed("set_foreground"')
=======
    assert 'timed("set_foreground_fast"' in block
    assert 'timed("set_foreground_attached"' in block
    attach = block.index("AttachThreadInput(current_thread, foreground_thread, True)")
    foreground = block.index('timed("set_foreground_attached"')
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    detach = block.index("AttachThreadInput(current_thread, foreground_thread, False)")
    assert attach < foreground < detach
    assert "AttachThreadInput(current_thread, target_thread, True)" in block
    assert "AttachThreadInput(current_thread, target_thread, False)" in block

def test_104_low_level_keyboard_hook_has_its_own_message_thread() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "class GlobalKeyboardHook", "class CropCanvas")
    assert 'name="PEARL-HotkeyThread"' in block
    assert "RegisterHotKey" in block
    assert "WM_HOTKEY" in block
    assert "GetMessageW" in block
    assert "PostThreadMessageW" in block
    assert "_snapshot_allows" in block
    assert "self._should_handle" not in block

def test_104_location_poll_is_lightweight_and_timed() -> None:
    main = source("app/main_window.py")
    block = between(main, "def _apply_buffered_location_ui", "def on_locations_refreshed")
    assert "refresh_esi_location_labels" in block
    assert "refresh_esi_character_widgets" not in block
    assert "Location UI apply took" in block
    helper = between(main, "def refresh_esi_location_labels", "def _navigation_target_text")
    assert "teamwork_tool.refresh_esi_characters" not in helper
    assert "industrial_production_page.refresh_esi_characters" not in helper
    assert "refresh_buyer_character_options" not in helper
    assert "refresh_intel_character_options" not in helper
    assert "refresh_killfeed_reference_characters" not in helper

def test_104_gui_pressure_is_bounded() -> None:
    main = source("app/main_window.py")
    bg = source("app/background_tasks.py")
    preview = source("app/preview_tool.py")
    map_widget = source("app/map_tool/widget.py")
    assert "drain(maximum=24, time_budget_ms=8.0)" in main
    assert "time_budget_ms" in bg
    assert "Background completion callback took" in bg
    assert "self.focus_timer.setInterval(1_000 if self._lite_mode else 500)" in preview
    assert "self.animation_timer.setInterval(33)" in map_widget
    assert "self.live_preview_timer.setInterval(250)" in preview
    capture = between(preview, "def capture_client_pixmap", "class CropPreview")
    assert "dwmapi.DwmFlush()" not in capture
