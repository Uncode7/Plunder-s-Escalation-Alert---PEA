from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_clearing_route_drops_both_visible_and_cached_ab_route():
    main = source("app/main_window.py")
    block = main.split("def clear_current_navigation_route", 1)[1].split("def clear_recommended_route", 1)[0]
    assert "self.current_jump_route_result = None" in block
    assert "self.temporary_route_result = None" in block
    assert "self.current_fuel_result = None" in block


def test_clear_cancels_deferred_location_route_continuations():
    main = source("app/main_window.py")
    block = main.split("def _invalidate_pending_navigation_result", 1)[1].split("def _after_route_clear", 1)[0]
    assert "self._calculate_after_location_refresh = False" in block
    assert "self._calculate_temporary_after_location_refresh = False" in block
    assert "self._recommend_after_location_refresh = False" in block


def test_new_ab_calculation_hides_old_route_and_fuel_immediately():
    main = source("app/main_window.py")
    block = main.split("def calculate_temporary_navigation", 1)[1].split("def _calculate_navigation_entry", 1)[0]
    assert "self.current_jump_route_result = None" in block
    assert "self.current_fuel_result = None" in block
    assert 'self._explicit_map_route_source = "calculating"' in block


def test_teamwork_has_separate_persistent_ledger_and_sale_history_ui():
    widget = source("app/teamwork_widget.py")
    ledger = source("app/teamwork_ledger.py")
    paths = source("app/app_paths.py")
    assert "TeamworkLedgerStore" in widget
    assert "finish_current_run" in widget
    assert "settle_selected_runs" in widget
    assert "payout_preview" in ledger
    assert "os.replace" in ledger
    assert "teamwork_ledger.json" in paths
    assert "teamwork_backups" in paths
