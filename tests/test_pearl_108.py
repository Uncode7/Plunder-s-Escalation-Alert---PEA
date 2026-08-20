from pathlib import Path

from app.location_escalation_import import parse_locations_clipboard
from app.teamwork import apply_participant_standard


ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_108_locations_import_keeps_old_manual_parser_and_adds_isolated_flow() -> None:
    main = source("app/main_window.py")
    assert "def add_manual_escalations_from_text" in main
    assert "def import_locations_clipboard" in main
    assert "parse_locations_clipboard" in main
    assert 'self.locations_import_button.clicked.connect(self.show_locations_import_dialog)' in main
    assert 'reason="manual_locations_clipboard"' in main


def test_108_bookmark_expiry_never_controls_escalation_expiration() -> None:
    rows, issues = parse_locations_clipboard(
        "10-10 22H\tCoordinate\t10\tG-D0N3\t6I-3VX\tTenerifis\t2026.08.18 15:31\t2026.08.30 00:00\tZanmeitaiyang"
    )
    assert issues == []
    assert rows[0].remaining_time == "22H"
    assert rows[0].ping_timestamp.isoformat() == "2026-08-18T15:31:00"


def test_108_bulk_participant_standard_defaults_to_open_escalations_only() -> None:
    values = [
        {"id": "a", "system": "A-A", "status": "active", "participants": ["old"]},
        {"id": "b", "system": "B-B", "status": "completed", "participants": ["historical"]},
        {"id": "c", "system": "C-C", "status": "failed", "participants": ["failed-history"]},
    ]
    updated, changed = apply_participant_standard(values, ["m1", "m2"])
    assert changed == 1
    assert updated[0]["participants"] == ["m1", "m2"]
    assert updated[1]["participants"] == ["historical"]
    assert updated[2]["participants"] == ["failed-history"]


def test_108_bulk_participant_standard_can_explicitly_include_closed_rows() -> None:
    values = [
        {"id": "a", "system": "A-A", "status": "active", "participants": []},
        {"id": "b", "system": "B-B", "status": "completed", "participants": ["old"]},
    ]
    updated, changed = apply_participant_standard(values, ["m1"], only_unfinished=False)
    assert changed == 2
    assert all(row["participants"] == ["m1"] for row in updated)


def test_108_teamwork_has_bulk_remove_and_archive_cleanup_signal() -> None:
    widget = source("app/teamwork_widget.py")
    main = source("app/main_window.py")
    assert "archivedEscalations = Signal(object)" in widget
    assert "def remove_selected_escalations" in widget
    assert "def remove_all_escalations" in widget
    assert "def edit_all_participants" in widget
    assert "self.archivedEscalations.emit(archived_source_ids)" in widget
    assert "self.teamwork_tool.archivedEscalations.connect(self._on_teamwork_escalations_archived)" in main
    assert "def _on_teamwork_escalations_archived" in main
