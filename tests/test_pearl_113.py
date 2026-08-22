from app.location_escalation_import import parse_location_label, parse_locations_clipboard


def test_113_location_duration_accepts_plus_hour_and_spacing_variants() -> None:
    cases = {
        "10-10 13+": "13H",
        "10-10 +13": "13H",
        "10-10 13 +": "13H",
        "10-10 + 13": "13H",
        "10-10 13h": "13H",
        "10-10 13 h": "13H",
        "10-10 13hr": "13H",
        "10-10 13 hr": "13H",
        "10-10 +13h": "13H",
        "10-10 + 13h": "13H",
        "10-10 +13hr": "13H",
        "10-10 + 13 hr": "13H",
        "10-10 13+h": "13H",
        "10-10 13 + hr": "13H",
        "10-10 ＋13HR": "13H",
        "10-10 ＋ 13 HR": "13H",
    }
    for label, expected in cases.items():
        assert parse_location_label(label) == ("10-10", expected)


def test_113_bare_number_is_not_silently_interpreted_as_duration() -> None:
    assert parse_location_label("10-10 13") is None


def test_113_user_plus_clipboard_sample_imports_all_six_rows() -> None:
    text = """10-10 13+\tCoordinate\t3\tQRBN-M\tAU-S0B\tTenerifis\t2026.08.20 11:18\t-\tZora05
10-10 16+\tCoordinate\t2\tS4-9DN\tQP6B-I\tTenerifis\t2026.08.20 11:18\t-\tZora03
10-10 16+\tCoordinate\t3\tBW-WJ2\tQP6B-I\tTenerifis\t2026.08.20 11:19\t-\tZora03
10-10 19+\tCoordinate\t5\tH-HWQR\tAU-S0B\tTenerifis\t2026.08.20 11:22\t-\tZora04
10-10 22+\tCoordinate\t3\t9-MJVQ\tE-IFSA\tTenerifis\t2026.08.20 11:16\t-\tZora02
10-10 22+\tCoordinate\t6\tG1-0UI\tF5-O9O\tTenerifis\t2026.08.20 13:17\t-\tYellowSteal"""
    rows, issues = parse_locations_clipboard(text)

    assert issues == []
    assert len(rows) == 6
    assert [row.system for row in rows] == [
        "QRBN-M", "S4-9DN", "BW-WJ2", "H-HWQR", "9-MJVQ", "G1-0UI"
    ]
    assert [row.remaining_time for row in rows] == [
        "13H", "16H", "16H", "19H", "22H", "22H"
    ]
    assert rows[-1].creator == "YellowSteal"


def test_113_expiry_remains_irrelevant_with_plus_duration() -> None:
    rows, issues = parse_locations_clipboard(
        "10-10 + 13 hr\tCoordinate\t3\tQRBN-M\tAU-S0B\tTenerifis\t"
        "2026.08.20 11:18\t2099.12.31 23:59\tZora05"
    )
    assert issues == []
    assert len(rows) == 1
    assert rows[0].remaining_time == "13H"
    assert rows[0].ping_timestamp.strftime("%Y.%m.%d %H:%M") == "2026.08.20 11:18"


def test_113_opening_locations_importer_always_replaces_stale_preview_from_clipboard() -> None:
    from pathlib import Path
    import ast

    source_path = Path(__file__).resolve().parents[1] / "app" / "main_window.py"
    text = source_path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "MainWindow")
    method = next(
        node for node in cls.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == "show_locations_import_dialog"
    )
    segment = ast.get_source_segment(text, method) or ""

    assert "_replace_locations_import_from_clipboard()" in segment
    assert "if not self.locations_import_edit.toPlainText().strip()" not in segment


def test_113_clipboard_replace_helper_overwrites_buffer_and_refreshes_preview() -> None:
    from pathlib import Path
    import ast

    source_path = Path(__file__).resolve().parents[1] / "app" / "main_window.py"
    text = source_path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "MainWindow")
    method = next(
        node for node in cls.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == "_replace_locations_import_from_clipboard"
    )
    segment = ast.get_source_segment(text, method) or ""

    assert "QApplication.clipboard().text()" in segment
    assert "self.locations_import_edit.setPlainText(clipboard_text)" in segment
    assert "self._refresh_locations_import_preview()" in segment
