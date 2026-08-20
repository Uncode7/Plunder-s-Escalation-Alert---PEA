from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def test_version_0410():
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

def test_recommend_button_and_shortest_route_placeholder_are_present():
    main = source("app/main_window.py")
    assert 'navigation_recommend_button.setVisible(True)' in main
    assert 'navigation_shortest_route' in main

def test_detached_primary_button_returns_map_and_handles_are_overlay_widgets():
    main = source("app/main_window.py")
    detached = source("app/detached_map.py")
    assert 'self.attach_map()' in main[main.index('def toggle_detached_map'):main.index('def show_map_display_settings')]
    assert 'self.anchor = DragAnchor(self)' in detached
    assert 'self.resize_anchor = ResizeAnchor(self)' in detached
    assert 'WindowsApi.begin_window_move' in detached

def test_active_follow_is_disabled_by_manual_region_selection():
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert 'manualRegionSelected.connect(self._disable_follow_active_client)' in main
    assert 'self.region_combo.activated.connect' in widget

def test_quick_routes_pharolux_and_windows_notification_option_exist():
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert 'map_calculate_quick_gate_route' in main
    assert 'map_calculate_quick_jump_route' in main
    assert 'find_accessible_pharolux' in main
    assert 'findPharoluxRequested' in widget
    assert 'disable_windows_alert_balloons' in main
    assert 'quickJumpRequested' in widget

def test_intel_rows_hide_author_and_filter_does_not_autocheck_matches():
    main = source("app/main_window.py")
    assert 'display_message = f"{time_text} - {message}"' in main
    assert 'checked = channel in selected' in main
    assert 'checked = channel in selected or' not in main

def test_external_region_nodes_are_pushed_outside_main_footprint():
    widget = source("app/map_tool/widget.py")
    assert 'Some imported layouts place connected systems' in widget
    assert 'point.setX' in widget and 'point.setY' in widget
