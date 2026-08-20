from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_danger_zone_is_outline_and_intel_alerts_are_filled() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'QPen(QColor(236, 205, 76, alpha), 1.6)' in widget
    assert 'QBrush(Qt.BrushStyle.NoBrush)' in widget
    assert 'color = QColor("#ffffff")' in widget
    assert 'edge_color = QColor("#ffffff")' in widget
    assert 'color = QColor("#e5383b")' in widget
    assert 'edge_color = QColor("#ff9f1c")' in widget
    assert 'QBrush(color)' in widget


def test_market_offer_events_follow_purchase_and_unavailable_states() -> None:
    main = source("app/main_window.py")
    assert '"mapMarketEventId"' in main
    assert '"purchased"' in main
    assert '"unavailable" if mark_unavailable else "available"' in main
    assert '"outdated"' in main
    assert '_record_market_offer_events(' in main


def test_route_clear_actions_do_not_call_fuel_commit_paths() -> None:
    main = source("app/main_window.py")
    start = main.index("    def clear_temporary_route")
    end = main.index("    def map_set_destination_for_character", start)
    clear_block = main[start:end]
    for forbidden in (
        "_commit_fuel_events(",
        "add_current_fuel_to_expenses(",
        "add_temporary_fuel_to_expenses(",
        "record_detected_black_ops_jump(",
    ):
        assert forbidden not in clear_block
    assert "Pending/confirmed fuel expense records are intentionally untouched" in clear_block
    assert "Existing pending and confirmed expenses remain exactly as recorded" in clear_block


def test_separate_clear_buttons_exist_near_route_sections() -> None:
    main = source("app/main_window.py")
    for name in (
        "navigation_clear_temporary_button",
        "navigation_clear_current_button",
        "navigation_clear_recommended_button",
    ):
        assert name in main


def test_cached_unknown_ansiblex_are_promoted_and_auto_discovery_is_one_shot() -> None:
    main = source("app/main_window.py")
    assert 'if link.enabled and link.state == "unknown":' in main
    assert 'state="active"' in main
    assert "if self._ansiblex_auto_discovery_started:" in main
    assert "self._ansiblex_auto_discovery_started = True" in main
    assert "QTimer.singleShot(1200, self.auto_discover_ansiblex_esi)" in main
    assert "def run_ansiblex_task" in main
    assert "self.run_navigation_task(task, self.on_ansiblex_discovered)" not in main


def test_saved_ansiblex_render_green_unless_disabled() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'QColor("#42ff9b") if enabled and state != "disabled"' in widget
    assert 'QColor("#ff4f5f")' in widget
