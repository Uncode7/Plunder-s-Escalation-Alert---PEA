from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def test_088_version_identity() -> None:
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")

def test_088_all_preview_switch_paths_converge_on_activate_client() -> None:
    preview = source("app/preview_tool.py")
    assert "display.activated.connect(self.activate_client)" in preview
    assert 'self.activate_client(target_hwnd, source=source)' in preview
    assert 'self.activate_client(self.last_activated_hwnd, source="hotkey:last")' in preview

def test_088_restores_084_windows_foreground_activation_contract() -> None:
    preview = source("app/preview_tool.py")
    block = preview.split("def activate_window", 1)[1].split("def minimize_window", 1)[0]
    assert "user32.BringWindowToTop(hwnd)" not in block
    assert "user32.SetFocus(preferred_focus)" in block
    assert "user32.SetForegroundWindow(target)" in block
    assert "AttachThreadInput(current_thread, foreground_thread, True)" in block
    assert "AttachThreadInput(current_thread, foreground_thread, False)" in block
    assert "target_thread" in block
    assert "SetActiveWindow" in block
    assert "SetWindowPos" not in block
    assert "WindowsApi.root_window(hwnd)" in block
    assert "_retry_client_activation" not in preview

def test_088_thumbnail_click_remains_synchronous() -> None:
    preview = source("app/preview_tool.py")
    display = preview.split("class PreviewDisplay", 1)[1]
    mouse = display.split("def mousePressEvent", 1)[1].split("def mouseMoveEvent", 1)[0]
    assert "self.activated.emit(int(self.client.hwnd))" in mouse
    assert "QTimer.singleShot(0" not in mouse
