from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def test_version_and_network_identity_are_current() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

def test_map_workspace_uses_left_feeds_center_map_and_right_controls() -> None:
    main = source("app/main_window.py")
    assert 'self.map_feeds_splitter = QSplitter(Qt.Orientation.Vertical)' in main
    assert 'self.map_workspace_splitter = QSplitter(Qt.Orientation.Horizontal)' in main
    assert 'self.map_workspace_splitter.addWidget(self.map_feeds_splitter)' in main
    assert 'self.map_routes_splitter.addWidget(self.map_attached_holder)' in main
    assert 'self.map_routes_splitter.addWidget(navigation_panel)' in main
    assert 'self.tabs.addTab(self.map_routes_page, "")' in main
    assert 'self.map_routes_page.setMinimumSize(0, 0)' in main

def test_map_sections_can_collapse_and_are_toggled_from_main_window() -> None:
    main = source("app/main_window.py")
    assert 'self.map_workspace_splitter.setChildrenCollapsible(True)' in main
    assert 'self.map_routes_splitter.setChildrenCollapsible(True)' in main
    assert 'self.map_feeds_splitter.setChildrenCollapsible(True)' in main
    assert 'def _toggle_map_feeds' in main
    assert 'def _toggle_map_panels' in main

def test_attached_map_has_no_forced_minimum_size() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'self.setMinimumSize(0, 0)' in widget
    assert 'self.view.setMinimumSize(0, 0)' in widget


def test_regional_feed_moves_standings_options_to_compact_settings_dialog() -> None:
    main = source("app/main_window.py")
    assert 'self.killfeed_settings_button = QToolButton()' in main
    assert 'self.killfeed_settings_dialog = QDialog(self)' in main
    assert 'self.killfeed_reference_combo = ClickOnlyComboBox()' in main
    assert 'self.killfeed_table = QTableWidget(0, 3)' in main


def test_main_window_can_shrink_while_workspace_sections_collapse() -> None:
    main = source("app/main_window.py")
    assert 'self.setMinimumSize(640, 420)' in main
