from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def test_110_region_selector_cannot_be_crushed_by_parent_toolbar() -> None:
    widget = source("app/map_tool/widget.py")
    assert "region_combo_width = max(440, min(560, longest_region + 120))" in widget
    assert "self.region_combo.setFixedWidth(region_combo_width)" in widget
    assert "self.region_combo.setMinimumContentsLength(28)" in widget
    assert "AdjustToMinimumContentsLengthWithIcon" in widget
    assert "self.toolbar_widget.setMinimumWidth(region_combo_width + 500)" in widget
    assert "QSizePolicy.Policy.MinimumExpanding" in widget


def test_110_wm_hotkey_never_switches_foreground_inside_key_delivery() -> None:
    preview = source("app/preview_tool.py")
    fire = between(preview, "def _fire(", "def install(")
    assert "self.hotkeyPressed.emit(hotkey)" in fire
    assert "SetForegroundWindow" not in fire
    assert "activate_window" not in fire
    assert "hotkeyWindowActivated" not in preview

def test_110_hotkey_hook_snapshot_contains_only_detection_context_not_activation_targets() -> None:
    preview = source("app/preview_tool.py")
    hook = between(preview, "class GlobalKeyboardHook", "class CropCanvas")
    assert "_snapshot_eve_roots" in hook
    assert "_snapshot_custom_roots" in hook
    assert "_snapshot_direct_targets" not in hook
    assert "_snapshot_cycle_targets" not in hook
    assert "_native_window_target" not in hook
    manager_snapshot = between(preview, "def _refresh_hotkey_hook_snapshot", "def _direct_hotkey_candidates")
    assert "direct_targets=" not in manager_snapshot
    assert "cycle_targets=" not in manager_snapshot

def test_110_manager_owns_switch_and_applies_border_only_after_safe_activation() -> None:
    preview = source("app/preview_tool.py")
    manager = between(preview, "def activate_client", "def _top_context_active")
    runtime = source("app/preview_switch_runtime.py")
    assert "self.switch_runtime.request" in manager
    assert "if not self._blocking_inputs(current):" in runtime
    assert "SetForegroundWindow" not in manager
    assert "self._apply_immediate_active_state" in manager
    assert "if not result.activated:" in manager

def test_110_existing_thumbnail_mouse_only_contract_remains() -> None:
    preview = source("app/preview_tool.py")
    display = between(preview, "class PreviewDisplay", "class WindowsEventBridge")
    assert "WindowDoesNotAcceptFocus" in display
    assert "setFocusPolicy(Qt.FocusPolicy.NoFocus)" in display
    mouse = between(display, "def mousePressEvent", "def mouseMoveEvent")
    assert "event.modifiers()" not in mouse
    assert "QApplication.keyboardModifiers()" not in preview
