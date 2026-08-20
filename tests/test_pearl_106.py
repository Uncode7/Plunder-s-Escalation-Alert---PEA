from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def test_106_identity_and_scope_contract() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    assert "**Base verificada:** PEARL 1.1.0" in scopes
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    assert "**Base verificada:** PEARL 1.0.6" in scopes
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert "**Total de scopes autenticados atualmente:** 14" in scopes
    assert "esi-industry.read_character_jobs.v1" in scopes


def test_106_primary_hotkey_delivery_uses_registerhotkey_wm_hotkey() -> None:
    preview = source("app/preview_tool.py")
    hook = between(preview, "class GlobalKeyboardHook", "class CropCanvas")
    assert "RegisterHotKey" in hook
    assert "UnregisterHotKey" in hook
    assert "WM_HOTKEY = 0x0312" in hook
    assert 'name="PEARL-HotkeyThread"' in hook
    assert "self._registered_ids" in hook
    assert 'self._fire(hotkey, "wm_hotkey")' in hook


def test_106_low_level_hook_is_only_fallback_for_registration_failure() -> None:
    preview = source("app/preview_tool.py")
    hook = between(preview, "class GlobalKeyboardHook", "class CropCanvas")
    assert "self._fallback_hotkeys" in hook
    assert "if bool(user32.RegisterHotKey" in hook
    assert "failed.add(hotkey)" in hook
    assert "if code == self.HC_ACTION and self._fallback_hotkeys" in hook
    assert 'self._fire(text, "low-level-fallback")' in hook


def test_106_registration_follows_foreground_context() -> None:
    preview = source("app/preview_tool.py")
<<<<<<< HEAD
    confirm = between(preview, "def _confirm_foreground_change", "def activate_client")
    hook = between(preview, "class GlobalKeyboardHook", "class CropCanvas")
    assert "self._refresh_hotkey_registration_context(foreground)" in confirm
    registration = between(preview, "def _refresh_hotkey_registration_context", "def _apply_immediate_active_state")
    assert "active != self._last_hotkey_context_active" in registration
    assert "hook.refresh_context(foreground)" in registration
=======
    confirm = between(preview, "def _confirm_foreground_change", "def _modifier_text")
    hook = between(preview, "class GlobalKeyboardHook", "class CropCanvas")
    assert "hook.refresh_context(WindowsApi.foreground_window())" in confirm
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert "if not self._context_active():" in hook
    assert "self._unregister_all()" in hook
    assert "user32.PostThreadMessageW(self._thread_id, self.WM_REFRESH" in hook


def test_106_activation_restores_focus_without_blocking_bring_to_top() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def activate_window(", "def minimize_window")
    assert "user32.BringWindowToTop(" not in block
<<<<<<< HEAD
    assert "AttachThreadInput(current_thread, foreground_thread, True)" in block
    assert "AttachThreadInput(current_thread, target_thread, True)" in block
    assert 'timed("set_foreground", lambda: user32.SetForegroundWindow(target))' in block
    assert 'timed("set_active", lambda: user32.SetActiveWindow(target))' in block
    assert 'timed("set_focus", lambda: user32.SetFocus(preferred_focus))' in block
    assert "GetGUIThreadInfo(target_thread" in block
=======
    assert 'timed("set_foreground_fast", lambda: user32.SetForegroundWindow(target))' in block
    assert 'timed("set_focus_fast", lambda: user32.SetFocus(target))' in block
    assert "AttachThreadInput(current_thread, foreground_thread, True)" in block
    assert "AttachThreadInput(current_thread, target_thread, True)" in block
    assert 'timed("set_foreground_attached", lambda: user32.SetForegroundWindow(target))' in block
    assert 'timed("set_focus_attached", lambda: user32.SetFocus(target))' in block
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert "AttachThreadInput(current_thread, target_thread, False)" in block
    assert "AttachThreadInput(current_thread, foreground_thread, False)" in block
    assert "ctypes.byref(foreground_pid)" in block
    assert "ctypes.byref(target_pid)" in block


def test_106_shared_hotswap_and_cycle_have_distinct_dispatch_sources() -> None:
    preview = source("app/preview_tool.py")
    handle = between(preview, "def handle_hotkey", "def _ordered_candidates")
    cycle = between(preview, "def _cycle_candidates", "def set_profile_enabled")
    assert 'mode=shared' in handle
    assert 'source="hotkey:shared"' in handle
    assert 'source: str = "hotkey:cycle"' in cycle
    assert 'self.activate_client(target_hwnd, source=source)' in cycle
    assert 'source="hotkey:cycle"' in cycle


def test_106_shared_hotkey_still_uses_only_open_clients_in_cycle_order() -> None:
    preview = source("app/preview_tool.py")
    direct = between(preview, "def _direct_hotkey_candidates", "def handle_hotkey")
    assert "shared_hotkey_targets(self.profiles, self.clients.keys(), value)" in direct
    assert "if key in self.clients" in direct
    assert 'get("cycle_order", 0)' in direct
