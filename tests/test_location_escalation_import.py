from app.location_escalation_import import parse_location_label, parse_locations_clipboard


def test_chinese_angel_shipyard_labels_extract_type_and_remaining_hours() -> None:
    assert parse_location_label("13H天使海军造船厂") == ("10-10", "13H")
    assert parse_location_label("开15H天使海军造船厂") == ("10-10", "15H")
    assert parse_location_label("10-10 22H") == ("10-10", "22H")


def test_locations_clipboard_ignores_bookmark_expiry_for_escalation_timer() -> None:
    text = (
        "10-10 22H\tCoordinate\t10\tG-D0N3\t6I-3VX\tTenerifis\t2026.08.18 15:31\t2099.01.01 00:00\tZanmeitaiyang\n"
        "开15H天使海军造船厂\tCoordinate\t3\tFE-6YQ\tCL-QB2\tTenerifis\t2026.08.18 12:53\t-\ttuhe002"
    )
    rows, issues = parse_locations_clipboard(text)
    assert issues == []
    assert len(rows) == 2
    assert rows[0].remaining_time == "22H"
    assert rows[0].ping_timestamp.isoformat() == "2026-08-18T15:31:00"
    assert rows[0].creator == "Zanmeitaiyang"
    assert rows[1].remaining_time == "15H"
    assert rows[1].system == "FE-6YQ"


def test_locations_clipboard_supports_missing_expiry_column() -> None:
    text = "13H天使海军造船厂\tCoordinate\t5\tW4E-IT\tWTE-CK\tImmensea\t2026.08.18 13:34\ttuhe007"
    rows, issues = parse_locations_clipboard(text)
    assert issues == []
    assert len(rows) == 1
    assert rows[0].creator == "tuhe007"
    assert rows[0].region == "Immensea"


def test_unrecognized_rows_are_reported_instead_of_guessing() -> None:
    rows, issues = parse_locations_clipboard(
        "Unknown label\tCoordinate\t2\tZMV9-A\tCL-QB2\tTenerifis\t2026.08.18 12:42\t-\ttuhe005"
    )
    assert rows == []
    assert len(issues) == 1
    assert issues[0].reason == "label"
