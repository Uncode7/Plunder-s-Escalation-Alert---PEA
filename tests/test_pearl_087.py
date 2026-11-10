from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_087_version_identity() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    assert "user_agent(" in source("app/universe.py")
    assert "user_agent(" in source("app/killfeed.py")
    assert "user_agent(" in source("app/map_live_data.py")
    assert "PEARL 1.1.10" in source("build_exe.bat")


def test_087_thumbnail_switch_starts_on_mouse_release() -> None:
    preview = source("app/preview_tool.py")
    display = preview.split("class PreviewDisplay", 1)[1]
    press = display.split("def mousePressEvent", 1)[1].split("def mouseMoveEvent", 1)[0]
    release = display.split("def mouseReleaseEvent", 1)[1].split("def enterEvent", 1)[0]
    assert "self._left_activation_pending = True" in press
    assert "self.activated.emit(int(self.client.hwnd))" in release

def test_087_activation_uses_independent_native_switch_runtime() -> None:
    preview = source("app/preview_tool.py")
    activation = preview.split("def activate_client", 1)[1].split("def _refresh_hotkey_hook_snapshot", 1)[0]
    assert "self.switch_runtime.request" in activation
    assert "input_neutral_timer" not in activation
    windows_activation = preview.split("def activate_window", 1)[1].split("def minimize_window", 1)[0]
    assert "SetForegroundWindow(target)" in windows_activation
    assert "AttachThreadInput" not in windows_activation
    assert "SetFocus(" not in windows_activation
