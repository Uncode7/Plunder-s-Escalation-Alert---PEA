from pathlib import Path

from app.location_escalation_import import (
    location_row_identity,
    parse_location_label,
    parse_locations_clipboard,
)
from app.matcher import canonical_escalation_type


ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_109_market_notation_normalizer_accepts_existing_1010_variants() -> None:
    cases = {
        "10/10": "10-10",
        "10-10": "10-10",
        "10.10": "10-10",
        "10 10": "10-10",
        "1010": "10-10",
        "9/10": "9-10",
        "8.10": "8-10",
        "7 10": "7-10",
    }
    for text, expected in cases.items():
        assert canonical_escalation_type(text) == expected


def test_109_location_label_reuses_tolerant_type_rules_and_context_shorthand() -> None:
    labels = (
        "10/10 22H",
        "10-10 22H",
        "10.10 22h",
        "10 10 22h",
        "1010 22h",
        "10 22h",
    )
    for label in labels:
        assert parse_location_label(label) == ("10-10", "22H")


def test_109_location_context_shorthand_does_not_turn_unrelated_number_into_type() -> None:
    assert parse_location_label("bookmark 10 abc 22h") is None
    assert parse_location_label("jumps 10 something 22h") is None


def test_109_user_clipboard_sample_imports_all_nine_rows_and_keeps_both_w4eit() -> None:
    text = """10 22h\tCoordinate\t9\t8-4KME\tBZZ-1U\tTenerifis\t2026.08.18 16:08\t-\tIbatei
10-10 22H\tCoordinate\t10\tG-D0N3\t6I-3VX\tTenerifis\t2026.08.18 15:31\t-\tZanmeitaiyang
10-10 22h\tCoordinate\t8\t9-980U\tW-3E44\tTenerifis\t2026.08.18 15:24\t-\tzuiwohaitang05
13H天使海军造船厂\tCoordinate\t5\tW4E-IT\tWTE-CK\tImmensea\t2026.08.18 13:34\t-\ttuhe007
开15H天使海军造船厂\tCoordinate\t3\tFE-6YQ\tCL-QB2\tTenerifis\t2026.08.18 12:53\t-\ttuhe002
开17H天使海军造船厂\tCoordinate\t8\t7YSF-E\tWTE-CK\tImmensea\t2026.08.18 12:41\t-\ttuhe003
开18H天使海军造船厂\tCoordinate\t3\tY-FZ5N\tEL8Z-M\tImmensea\t2026.08.18 12:45\t-\ttuhe003
开18H天使海军造船厂\tCoordinate\t5\tW4E-IT\tWTE-CK\tImmensea\t2026.08.18 12:40\t-\ttuhe004
开20H天使海军造船厂\tCoordinate\t2\tZMV9-A\tCL-QB2\tTenerifis\t2026.08.18 12:42\t-\ttuhe005"""
    rows, issues = parse_locations_clipboard(text)
    assert issues == []
    assert len(rows) == 9
    w4eit = [row for row in rows if row.system == "W4E-IT"]
    assert len(w4eit) == 2
    assert {(row.remaining_time, row.creator, row.ping_timestamp.strftime("%H:%M")) for row in w4eit} == {
        ("13H", "tuhe007", "13:34"),
        ("18H", "tuhe004", "12:40"),
    }
    assert rows[0].system == "8-4KME"
    assert rows[0].remaining_time == "22H"


def test_109_location_duplicate_identity_is_ping_specific_not_system_specific() -> None:
    rows, issues = parse_locations_clipboard(
        "13H天使海军造船厂\tCoordinate\t5\tW4E-IT\tWTE-CK\tImmensea\t2026.08.18 13:34\t-\ttuhe007\n"
        "开18H天使海军造船厂\tCoordinate\t5\tW4E-IT\tWTE-CK\tImmensea\t2026.08.18 12:40\t-\ttuhe004"
    )
    assert issues == []
    assert location_row_identity(rows[0]) != location_row_identity(rows[1])


def test_109_main_import_uses_ping_identity_helper() -> None:
    main = source("app/main_window.py")
    assert "duplicate_key = location_row_identity(row)" in main
    assert "source_label = offer_message.split" in main
