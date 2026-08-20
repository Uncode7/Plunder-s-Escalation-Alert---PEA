from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]

def test_105_version_and_scope_contract() -> None:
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

def test_105_hotkey_snapshot_tracks_eve_root_hwnds() -> None:
    preview = source("app/preview_tool.py")
    hook = between(preview, "class GlobalKeyboardHook", "class CropCanvas")
    assert "_snapshot_eve_roots" in hook
    assert "hotkey_foreground_context_allowed(" in hook
    refresh = between(preview, "def _refresh_hotkey_hook_snapshot", "def _direct_hotkey_candidates")
    assert "eve_roots={" in refresh
    assert "if client.is_eve" in refresh

def test_105_keeps_104_nonblocking_activation_contract() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def activate_window(", "def minimize_window")
    assert "user32.BringWindowToTop(" not in block
    assert "user32.SetFocus(" in block
<<<<<<< HEAD
    assert 'timed("set_foreground", lambda: user32.SetForegroundWindow(target))' in block
    assert "GetGUIThreadInfo(target_thread" in block
    assert "time.sleep(" not in block
=======
    assert 'timed("set_foreground_fast"' in block
    assert 'timed("set_foreground_attached"' in block
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_105_cycle_uses_root_hwnd_for_current_client() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def _cycle_candidates", "def cycle_clients")
    assert "current_root = WindowsApi.root_window(current) or current" in block
    assert "WindowsApi.root_window(client.hwnd) or client.hwnd" in block
    assert "if current_root in indexes" in block
