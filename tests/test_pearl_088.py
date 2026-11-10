from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def test_088_version_identity() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    assert "user_agent(" in source("app/universe.py")
    assert "user_agent(" in source("app/killfeed.py")
    assert "user_agent(" in source("app/map_live_data.py")
    assert "PEARL 1.1.10" in source("build_exe.bat")

def test_088_all_preview_switch_paths_converge_on_activate_client() -> None:
    preview = source("app/preview_tool.py")
    assert "display.activated.connect(self.activate_client)" in preview
    assert 'self.activate_client(target_hwnd, source=source)' in preview
    assert 'self.activate_client(self.last_activated_hwnd, source="hotkey:last")' in preview

def test_088_replaces_old_focus_transaction_with_conservative_foreground_contract() -> None:
    preview = source("app/preview_tool.py")
    block = preview.split("def activate_window", 1)[1].split("def minimize_window", 1)[0]
    assert "user32.BringWindowToTop" not in block
    assert "user32.SetForegroundWindow(target)" in block
    assert "AttachThreadInput" not in block
    assert "user32.SetFocus(" not in block
    assert "user32.SetActiveWindow(" not in block
    assert "SetWindowPos" not in block
    assert "WindowsApi.root_window(hwnd)" in block

def test_088_thumbnail_click_switches_on_release_without_timer_delay() -> None:
    preview = source("app/preview_tool.py")
    display = preview.split("class PreviewDisplay", 1)[1]
    press = display.split("def mousePressEvent", 1)[1].split("def mouseMoveEvent", 1)[0]
    release = display.split("def mouseReleaseEvent", 1)[1].split("def enterEvent", 1)[0]
    assert "self._left_activation_pending = True" in press
    assert "self.activated.emit(int(self.client.hwnd))" in release
    assert "QTimer.singleShot" not in release
    assert "QTimer.singleShot(0" not in release
