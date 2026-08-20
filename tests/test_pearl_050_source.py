from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_context_menu_uses_a_full_interaction_lock() -> None:
    widget = source("app/map_tool/widget.py")
    detached = source("app/detached_map.py")
    assert "def _begin_context_menu_lock" in widget
    assert "def _end_context_menu_lock" in widget
    assert "self._context_interaction_locked_until = time.monotonic() + 1.0" in widget
    assert "self._restore_context_view_state()" in widget
    assert "self._set_host_interaction_locked(True)" in widget
    assert "def set_interaction_locked" in detached


def test_map_context_menu_can_remove_jump_distances() -> None:
    widget = source("app/map_tool/widget.py")
    translations = source("app/translations.py")
    assert "clearJumpRangesRequested = Signal()" in widget
    assert "label_clear_jump_ranges" in widget
    assert "self.clearJumpRangesRequested.emit()" in widget
    assert "self.view.clearJumpRangesRequested.connect(self.clear_jump_range_simulations)" in widget
    assert '"map_remove_jump_distances"' in translations


def test_route_origin_column_is_compact_and_character_combo_is_wider() -> None:
    main = source("app/main_window.py")
    translations = source("app/translations.py")
    assert "def _fit_navigation_route_label_column" in main
    assert "label.setFixedWidth(width)" in main
    assert "self.navigation_origin_combo.setMinimumWidth(168)" in main
    assert 'self.tr("navigation_route_mode_compact")' in main
    assert '"navigation_route_mode_compact": "Modo"' in translations


def test_detached_timer_reuses_anchor_and_persists_display_options() -> None:
    timer = source("app/detached_timer.py")
    timers = source("app/timers.py")
    config = source("app/config.py")
    assert "class DetachedTimerWindow" in timer
    assert "self.anchor = DragAnchor(self)" in timer
    assert "self.resize_anchor = ResizeAnchor(self)" in timer
    assert "WA_TranslucentBackground" in timer
    assert "def toggle_overlay" in timers
    assert "def shutdown_overlay" in timers
    assert '"detached_timer_background_opacity": 0' in config
    assert '"detached_timer_always_on_top": False' in config
    assert '"detached_timer_handles_visible": True' in config


def test_version_is_050() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
