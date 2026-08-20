from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_is_043() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_all_dense_tabs_have_scroll_fallbacks() -> None:
    main = source("app/main_window.py")
    assert 'ScrollBarAsNeeded' in main
    assert 'self.tabs.addTab(self.map_routes_page, "")' in main
    assert 'self.map_routes_scroll = self.map_routes_page' in main
    assert 'self.timers_scroll = self._make_scrollable(self.timers_widget)' in main
    assert 'return self._make_scrollable(page)' in main
    assert 'QScrollBar:vertical' in main
    assert 'width: 6px' in main
    assert 'QScrollBar:horizontal' in main
    assert 'height: 6px' in main


def test_temporary_demo_content_is_disabled_for_existing_and_new_configs() -> None:
    main = source("app/main_window.py")
    timers = source("app/timers.py")
    config = source("app/config.py")
    assert '"ui_demo_placeholders": False' in config
    assert 'self.data["ui_demo_placeholders"] = False' in config
    assert 'self._demo_ui = False' in main
    assert 'self._demo_ui = False' in timers
    assert 'setPlaceholderText(self.text("timers_activity_placeholder"))' in timers


def test_map_and_feed_use_splitters_instead_of_crushing() -> None:
    main = source("app/main_window.py")
    assert 'self.map_routes_page.setMinimumSize(0, 0)' in main
    assert 'self.map_feeds_splitter.setChildrenCollapsible(True)' in main
    assert 'self.map_workspace_splitter.setChildrenCollapsible(True)' in main
    assert 'self.map_routes_splitter.setChildrenCollapsible(True)' in main


def test_timer_demo_has_completed_times_and_minimum_canvas() -> None:
    timers = source("app/timers.py")
    assert 'self.setMinimumSize(720, 620)' in timers
    assert '"18:42"' in timers
    assert '"23:07"' not in timers or 'duration_seconds' in timers
    assert 'self._display_history()' in timers
