from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_087_version_identity() -> None:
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


def test_087_thumbnail_click_is_not_deferred_outside_user_input_event() -> None:
    preview = source("app/preview_tool.py")
    display = preview.split("class PreviewDisplay", 1)[1]
    mouse = display.split("def mousePressEvent", 1)[1].split("def mouseMoveEvent", 1)[0]
    assert "self.activated.emit(int(self.client.hwnd))" in mouse
    assert "target_hwnd = int(self.client.hwnd)" not in mouse
    assert "QTimer.singleShot(0, lambda hwnd=target_hwnd" not in mouse


def test_087_activation_now_uses_the_known_good_shared_switch_path() -> None:
    preview = source("app/preview_tool.py")
    activation = preview.split("def activate_client", 1)[1].split("def _top_context_active", 1)[0]
    assert "activated = WindowsApi.activate_window(" in activation
    assert "self._confirm_foreground_change()" in activation
    assert "QTimer.singleShot(16" not in activation
    assert "QTimer.singleShot(90" not in activation
    assert "_retry_client_activation" not in activation
    windows_activation = preview.split("def activate_window", 1)[1].split("def minimize_window", 1)[0]
    assert "SetForegroundWindow(target)" in windows_activation
    assert "AttachThreadInput(current_thread, foreground_thread, True)" in windows_activation
    assert "target_thread" in windows_activation
    assert "AttachThreadInput(current_thread, target_thread, True)" in windows_activation
    assert "AttachThreadInput(current_thread, target_thread, False)" in windows_activation

