from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def test_110_region_selector_cannot_be_crushed_by_parent_toolbar() -> None:
    widget = source("app/map_tool/widget.py")
    assert "region_combo_width = max(220, min(320, longest_region + 56))" in widget
    assert "self.region_combo.setFixedWidth(region_combo_width)" in widget
    assert "self.region_combo.setMinimumContentsLength(14)" in widget
    assert "AdjustToMinimumContentsLengthWithIcon" in widget
    assert "self.toolbar_widget.setMinimumWidth(region_combo_width + 430)" in widget
    assert "QSizePolicy.Policy.MinimumExpanding" in widget


def test_110_wm_hotkey_switches_before_qt_dispatch() -> None:
    preview = source("app/preview_tool.py")
    direct = between(preview, "def activate_hotkey_window(", "def activate_window(")
    assert "SetForegroundWindow(target)" in direct
    assert "user32.AttachThreadInput(" not in direct
    assert "user32.SetFocus(" not in direct
    assert "user32.SetActiveWindow(" not in direct
    assert "time.sleep(" not in direct
    fire = between(preview, "def _fire(", "def install(")
    assert 'if source == "wm_hotkey":' in fire
    assert "WindowsApi.activate_hotkey_window(target, restore, diagnostics)" in fire
    assert "self.hotkeyWindowActivated.emit" in fire
    assert fire.index("WindowsApi.activate_hotkey_window") < fire.index("self.hotkeyWindowActivated.emit")


def test_110_native_hotkey_snapshot_contains_shared_and_cycle_targets() -> None:
    preview = source("app/preview_tool.py")
    snapshot = between(preview, "def _refresh_hotkey_hook_snapshot", "def _direct_hotkey_candidates") if False else preview
    assert "self._snapshot_direct_targets" in preview
    assert "self._snapshot_cycle_targets" in preview
    assert "def _native_window_target" in preview
    assert 'return (target, previous, "hotkey:shared", restore)' in preview
    assert 'return (target, previous, "hotkey:cycle", restore)' in preview
    manager_snapshot = between(preview, "def _refresh_hotkey_hook_snapshot", "def _direct_hotkey_candidates")
    assert "direct_targets=direct_targets" in manager_snapshot
    assert "cycle_targets=ordered_cycle" in manager_snapshot


def test_110_qt_is_post_switch_only_and_border_updates_without_poll_wait() -> None:
    preview = source("app/preview_tool.py")
    manager = between(preview, "def _native_hotkey_window_activated", "def activate_client")
    assert "WindowsApi.activate_window(" not in manager
    assert "self._apply_immediate_active_state(foreground)" in manager
    assert "self.foreground_refresh_timer.start()" in manager
    confirm = between(preview, "def _confirm_foreground_change", "def _native_hotkey_window_activated")
    assert "self._apply_immediate_active_state(foreground)" in confirm
    immediate = between(preview, "def _apply_immediate_active_state", "def _confirm_foreground_change")
    assert "self._last_foreground =" not in immediate
    assert "display.set_active(client_active)" in immediate


def test_110_existing_thumbnail_mouse_only_contract_remains() -> None:
    preview = source("app/preview_tool.py")
    display = between(preview, "class PreviewDisplay", "class WindowsEventBridge")
    assert "WindowDoesNotAcceptFocus" in display
    assert "setFocusPolicy(Qt.FocusPolicy.NoFocus)" in display
    mouse = between(display, "def mousePressEvent", "def mouseMoveEvent")
    assert "event.modifiers()" not in mouse
    assert "QApplication.keyboardModifiers()" not in preview
