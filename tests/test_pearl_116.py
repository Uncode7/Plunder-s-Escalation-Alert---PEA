from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]

def test_116_preview_switch_no_longer_has_artificial_settle_delay() -> None:
    runtime = source("app/preview_switch_runtime.py")
    preview = source("app/preview_tool.py")
    assert "settle_seconds" not in runtime
    assert "0.060" not in runtime
    assert "input_neutral_timer" not in preview
    assert "PreviewSwitchRuntime" in preview

def test_116_switch_runtime_waits_only_while_physical_input_is_down() -> None:
    runtime = source("app/preview_switch_runtime.py")
    assert "if not self._blocking_inputs(current):" in runtime
    assert "return current" in runtime
    assert "poll_seconds: float = 0.001" in runtime
    assert "latest-wins" in runtime

def test_116_windows_activation_never_mutates_or_joins_keyboard_state() -> None:
    preview = source("app/preview_tool.py")
    native = between(preview, "def activate_window(", "def minimize_window")
    assert "SetForegroundWindow(target)" in native
    assert "ShowWindowAsync" in native
    for forbidden in ("AttachThreadInput", "user32.SetActiveWindow(", "SetFocus(", "GetGUIThreadInfo", "BringWindowToTop", "keybd_event", "SendInput", "SetKeyboardState"):
        assert forbidden not in native

def test_116_hotkey_switch_can_bypass_qt_event_loop() -> None:
    preview = source("app/preview_tool.py")
    fire = between(preview, "def _fire(", "def install(")
    assert "handler = self._native_switch_handler" in fire
    assert "if bool(handler(hotkey))" in fire
    dispatch = between(preview, "def _dispatch_hotkey_native", "def _direct_hotkey_candidates")
    assert "self.switch_runtime.request" in dispatch
    assert "QTimer" not in dispatch

def test_116_crop_dialog_cannot_bypass_preview_manager_activation() -> None:
    preview = source("app/preview_tool.py")
    crop_dialog = between(preview, "class CropSelectionDialog", "class PreviewDisplay")
    assert "WindowsApi.activate_window" not in crop_dialog
    assert preview.count("WindowsApi.activate_window(") == 1

def test_116_no_synthetic_keyboard_input_exists_in_preview() -> None:
    preview = source("app/preview_tool.py")
    for forbidden in ("keybd_event", "SendInput(", "SetKeyboardState(", "PostMessageW(hwnd, WM_KEY", "SendMessageW(hwnd, WM_KEY"):
        assert forbidden not in preview

def test_116_inactive_clients_are_minimized_only_after_confirmed_switch() -> None:
    preview = source("app/preview_tool.py")
    completed = between(preview, "def _on_switch_runtime_completed", "def _refresh_hotkey_hook_snapshot")
    failure = completed.index("if not result.activated:")
    return_on_failure = completed.index("return", failure)
    minimize = completed.index("inactive_eve_windows(")
    assert failure < return_on_failure < minimize

def test_116_physical_input_scan_includes_keyboard_and_mouse_virtual_keys() -> None:
    preview = source("app/preview_tool.py")
    scan = between(preview, "def active_input_vks", "def activate_window")
    assert "for vk in range(0x01, 0xFF):" in scan
    assert "GetAsyncKeyState(vk)" in scan
    assert "& 0x8000" in scan

def test_116_low_level_fallback_consumes_full_key_lifecycle() -> None:
    preview = source("app/preview_tool.py")
    hook = between(preview, "def _hotkey_thread_main", "def uninstall(")
    assert "self._suppressed_fallback_vks.add(vk)" in hook
    assert "self._suppressed_fallback_vks.discard(vk)" in hook
    assert hook.count("return 1") >= 3
