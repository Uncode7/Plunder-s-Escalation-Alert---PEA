from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]

def test_105_version_and_scope_contract() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    assert "**Base verificada:** PEARL 1.1.10" in scopes
    assert "**Total de scopes autenticados atualmente:** 14" in scopes

def test_105_hotkey_snapshot_tracks_eve_root_hwnds() -> None:
    preview = source("app/preview_tool.py")
    hook = between(preview, "class GlobalKeyboardHook", "class CropCanvas")
    assert "_snapshot_eve_roots" in hook
    assert "hotkey_foreground_context_allowed(" in hook
    refresh = between(preview, "def _refresh_hotkey_hook_snapshot", "def _direct_hotkey_candidates")
    assert "eve_roots={" in refresh
    assert "if client.is_eve" in refresh

def test_105_keeps_nonblocking_input_safe_activation_contract() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def activate_window(", "def minimize_window")
    assert "user32.BringWindowToTop(" not in block
    assert "user32.SetForegroundWindow(target)" in block
    assert "AttachThreadInput" not in block
    assert "user32.SetFocus(" not in block
    assert "user32.SetActiveWindow(" not in block
    assert "time.sleep(" not in block

def test_105_cycle_uses_root_hwnd_for_current_client() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def _cycle_candidates", "def cycle_clients")
    assert "current_root = WindowsApi.root_window(current) or current" in block
    assert "WindowsApi.root_window(client.hwnd) or client.hwnd" in block
    assert "if current_root in indexes" in block
