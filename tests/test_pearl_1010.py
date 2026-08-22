from pathlib import Path

from app.location_escalation_import import location_clipboard_preview_rows
from app.map_live_data import (
    METALIMINAL_STORM_EFFECTS,
    normalize_incursions,
    normalize_storm_track_html,
)
from app.matcher import AlertMatcher

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _matcher() -> AlertMatcher:
    return AlertMatcher(
        system_to_region={
            "G-D0N3": "Tenerifis",
            "FE-6YQ": "Tenerifis",
            "W4E-IT": "Immensea",
            "7YSF-E": "Immensea",
        },
        selected_regions=["Tenerifis"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        keyword_mode="any",
        exact_system_match=True,
    )


def test_1010_location_preview_normalizes_columns_without_reformatting_labels() -> None:
    text = (
        "10-10 22H\tCoordinate\t10\tG-D0N3\t6I-3VX\tTenerifis\t2026.08.18 15:31\t-\tZanmeitaiyang\n"
        "开18H天使海军造船厂\tCoordinate\t5\tW4E-IT\tWTE-CK\tImmensea\t2026.08.18 12:40\ttuhe004"
    )
    rows = location_clipboard_preview_rows(text)
    assert len(rows) == 2
    assert all(len(row) == 9 for row in rows)
    assert rows[0] == (
        "10-10 22H", "Coordinate", "10", "G-D0N3", "6I-3VX", "Tenerifis",
        "2026.08.18 15:31", "-", "Zanmeitaiyang",
    )
    assert rows[1][0] == "开18H天使海军造船厂"
    assert rows[1][7] == ""
    assert rows[1][8] == "tuhe004"


def test_1010_outside_region_offer_is_detected_but_does_not_sound() -> None:
    result = _matcher().evaluate("10-10 W4E-IT 150m 18h")
    assert result.detected is True
    assert result.matched is False
    assert result.reason == "reason_outside_monitoring"
    assert result.system == "W4E-IT"
    assert len(result.systems) == 1
    assert result.systems[0].accepted is False


def test_1010_mixed_offer_keeps_monitored_and_outside_systems() -> None:
    result = _matcher().evaluate("10-10 G-D0N3 22h W4E-IT 18h 150m")
    assert result.detected is True
    assert result.matched is True
    assert [(row.system, row.accepted) for row in result.systems] == [
        ("G-D0N3", True),
        ("W4E-IT", False),
    ]


def test_1010_invalid_offer_is_not_promoted_to_detected() -> None:
    result = _matcher().evaluate("W4E-IT something unrelated")
    assert result.matched is False
    assert result.detected is False


def test_1010_worker_forwards_detected_outside_region_offers() -> None:
    workers = source("app/workers.py")
    assert 'if result.matched or bool(getattr(result, "detected", False)):' in workers


def test_1010_history_records_before_audio_gate_and_outside_buy_is_gray() -> None:
    main = source("app/main_window.py")
    trigger = main[main.index("    def trigger_alert("):main.index("    def add_history(")]
    assert trigger.index("self.add_history(channel, message, result)") < trigger.index("if not result.matched:")
    assert 'buy_button.setProperty("outsideMonitoring", not bool(item.accepted))' in main
    assert 'QPushButton[escalationState="ready"][outsideMonitoring="true"]' in source("app/ui_theme.py")
    assert "min(156" not in main
    assert "content_lines = max(system_lines + metadata_lines, visible_action_count, message_lines)" in main


def test_1010_map_help_belongs_to_fixed_toolbar_not_graphics_view() -> None:
    widget = source("app/map_tool/widget.py")
    assert "self.map_help_button = QToolButton()" in widget
    assert "toolbar.addWidget(self.map_help_button)" in widget
    assert "_map_help_button = QToolButton(self.viewport())" not in widget
    main = source("app/main_window.py")
    detach = main[main.index("    def detach_map("):main.index("    def attach_map(")]
    assert "self.map_tool.view" in detach
    assert "map_help_button" not in detach


def test_1010_incursion_normalizer_resolves_staging_and_infested_systems() -> None:
    payload = [{
        "constellation_id": 2001,
        "faction_id": 500019,
        "has_boss": True,
        "infested_solar_systems": [3001, 3002],
        "influence": 0.42,
        "staging_solar_system_id": 3001,
        "state": "mobilizing",
        "type": "Incursion",
    }]
    rows = normalize_incursions(payload, {3001: "AAA", 3002: "BBB"})
    assert rows[0]["systems"] == ["AAA", "BBB"]
    assert rows[0]["staging_system"] == "AAA"
    assert rows[0]["has_boss"] is True
    assert rows[0]["influence"] == 0.42


def test_1010_storm_tracker_parser_reads_current_semantic_columns() -> None:
    html = """
    <table><tr><th>Region</th><th>System</th><th>Name</th><th>Type</th><th>Last Report</th><th>Hours in System</th><th>Reported by</th></tr>
    <tr><td>Tenerifis</td><td>G-D0N3</td><td>Storm Alpha</td><td>Electric</td><td>2026-08-18 12:00</td><td>14</td><td>Scout</td></tr></table>
    """
    rows = normalize_storm_track_html(html)
    assert rows == [{
        "region": "Tenerifis",
        "system": "G-D0N3",
        "name": "Storm Alpha",
        "type": "Electric",
        "last_report": "2026-08-18 12:00",
        "hours_in_system": 14,
        "reported_by": "Scout",
    }]


def test_1010_storm_effects_and_rendering_contract() -> None:
    assert set(METALIMINAL_STORM_EFFECTS) == {"Gamma", "Electric", "Plasma", "Exotic"}
    widget = source("app/map_tool/widget.py")
    assert "def set_environmental_overlays(" in widget
    assert 'self.show_incursions: True' in widget
    assert 'self.show_storms: True' in widget
    assert 'row["strength"] = "strong" if int(distance) <= 1 else "weak"' in widget
    assert "incursions_by_system.get(name, [])" in widget
    assert "storms_by_system.get(name, [])" in widget
    assert "incursion_regions.get(name, [])" in widget
    assert "storm_regions.get(name, [])" in widget


def test_1010_environmental_sources_are_public_and_need_no_new_esi_scope() -> None:
    live = source("app/map_live_data.py")
    assert 'self._get_esi("/incursions/")' in live
    assert "EVE_SCOUT_STORM_TRACK_URL" in live
    scopes = source("app/esi_settings.py")
    assert "incursion" not in scopes.casefold()
    assert "storm" not in scopes.casefold()
