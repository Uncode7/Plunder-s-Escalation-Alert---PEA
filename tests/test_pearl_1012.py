from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def test_1012_identity_and_scope_contract() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    assert "**Base verificada:** PEARL 1.1.10" in scopes
    assert "**Total de scopes autenticados atualmente:** 14" in scopes


def test_1012_region_selector_reserves_room_for_region_names() -> None:
    widget = source("app/map_tool/widget.py")
    assert "longest_region" in widget
    assert "region_combo_width = max(440, min(560, longest_region + 120))" in widget
    assert "self.region_combo.setFixedWidth(region_combo_width)" in widget
    assert "self.region_combo.setMinimumContentsLength(28)" in widget
    assert "QSizePolicy.Policy.Fixed" in widget


def test_1012_tactical_icons_share_persistent_global_calibration() -> None:
    widget = source("app/map_tool/widget.py")
    for key in (
        '"tactical_icon_scale": 0.82',
        '"tactical_icon_offset_x": 0.0',
        '"tactical_icon_offset_y": 0.0',
        '"tactical_icon_spacing": 1.0',
        '("tactical_icon_scale", 0.35, 2.5, 0.05)',
        '("tactical_icon_offset_x", -120.0, 120.0, 1.0)',
        '("tactical_icon_offset_y", -120.0, 120.0, 1.0)',
        '("tactical_icon_spacing", 0.5, 3.0, 0.05)',
    ):
        assert key in widget
    translations = source("app/translations_1012.py")
    for key in (
        "map_cal_tactical_icon_scale",
        "map_cal_tactical_icon_offset_x",
        "map_cal_tactical_icon_offset_y",
        "map_cal_tactical_icon_spacing",
        "map_tactical_adjustments_tip",
    ):
        assert key in translations
    assert 'self.calibration_group.setToolTip(self.text("map_tactical_adjustments_tip"))' in widget
    assert 'self.text("map_tactical_adjustments_tip")' in widget


def test_1012_tactical_cluster_prevents_same_node_icon_pileup_everywhere() -> None:
    widget = source("app/map_tool/widget.py")
    helper = between(widget, "def _tactical_badge_layout", "def _draw_incursion_badge")
    assert "count = max(1, int(total))" in helper
    assert "angles = (-138.0, -42.0)" in helper
    assert "angles = (-150.0, -90.0, -30.0)" in helper
    assert "tactical_icon_spacing" in helper
    assert "tactical_icon_offset_x" in helper
    assert "tactical_icon_offset_y" in helper
    assert widget.count("tactical_badges: list[") >= 2
    assert widget.count("self._tactical_badge_layout(") >= 2
    assert '"wormhole"' in widget and '"incursion"' in widget and '"storm"' in widget


def test_1012_active_client_focus_centers_and_zooms_exact_system() -> None:
    widget = source("app/map_tool/widget.py")
    block = between(widget, "def focus_active_character_region", "def sync_dynamic_state")
    assert "self.selected_system = active_system" in block
    assert "item = self._node_items.get(active_system)" in block
    assert "self.view.resetTransform()" in block
    assert "self.view.scale(2.35, 2.35)" in block
    assert "self.view.centerOn(item)" in block
    main = source("app/main_window.py")
    assert "self.preview_tool.manager.activeClientChanged.connect(" in main
    assert "self._on_preview_foreground_changed" in main


def test_1012_window_activation_is_one_conservative_foreground_transaction() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def activate_window(", "def minimize_window")
    assert "user32.BringWindowToTop(" not in block
    assert "time.sleep(" not in block
    assert "user32.SetForegroundWindow(target)" in block
    assert "AttachThreadInput" not in block
    assert "user32.SetActiveWindow(" not in block
    assert "SetFocus(" not in block
    assert "GetGUIThreadInfo" not in block
    assert "WindowsApi.root_window(foreground_after)" in block

def test_1012_activation_leaves_focus_surface_selection_to_windows() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def activate_window(", "def minimize_window")
    assert "SetForegroundWindow(target)" in block
    assert "preferred_focus" not in block
    assert "GetGUIThreadInfo" not in block
    assert "SetFocus(" not in block

def test_1012_eve_to_eve_switch_does_not_recycle_registered_hotkeys() -> None:
    preview = source("app/preview_tool.py")
    block = between(preview, "def _refresh_hotkey_registration_context", "def _apply_immediate_active_state")
    assert "active != self._last_hotkey_context_active" in block
    assert "hook.refresh_context(foreground)" in block
    confirm = between(preview, "def _confirm_foreground_change", "def activate_client")
    assert "_refresh_hotkey_registration_context(foreground)" in confirm


def test_1012_verified_safe_switch_updates_active_border_and_map_after_activation() -> None:
    preview = source("app/preview_tool.py")
    activate = between(preview, "def activate_client", "def _top_context_active")
    assert "self.switch_runtime.request" in activate
    assert "if not result.activated:" in activate
    failure = activate.index("if not result.activated:")
    success = activate.index("self._apply_immediate_active_state", failure)
    assert failure < success
    assert "watchdog_enabled" in activate
    assert "self.foreground_refresh_timer.start()" in activate

def test_1012_thumbnails_are_strictly_mouse_only() -> None:
    preview = source("app/preview_tool.py")
    display = between(preview, "class PreviewDisplay", "class WindowsEventBridge")
    assert "WindowDoesNotAcceptFocus" in display
    assert "setFocusPolicy(Qt.FocusPolicy.NoFocus)" in display
    mouse = between(display, "def mousePressEvent", "def mouseMoveEvent")
    assert "event.modifiers()" not in mouse
    assert "QApplication.keyboardModifiers()" not in preview
    assert "Qt.MouseButton.LeftButton" in mouse
    assert "Qt.MouseButton.RightButton" in mouse
    assert "Qt.MouseButton.MiddleButton" in mouse
    translations = source("app/translations_1012.py")
    assert "mouse-only" in translations
    assert "Ctrl/Alt/Shift" in translations
