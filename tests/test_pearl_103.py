from __future__ import annotations

from pathlib import Path

from tests.test_pearl_091 import _industry_fixture

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_stock_column_keeps_full_inventory_when_plan_needs_less(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    plan = db.build_plan(100, 20, available_quantities={100: 64})
    row = {value.type_id: value for value in plan.rows}[100]

    assert row.required_quantity == 20
    assert row.available_quantity == 64
    assert row.build_quantity == 0
    assert row.runs == 0


def test_stock_display_changes_even_while_both_snapshots_cover_demand(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)

    first = db.build_plan(100, 2561, available_quantities={100: 5000})
    second = db.build_plan(100, 2561, available_quantities={100: 3000})
    first_row = {value.type_id: value for value in first.rows}[100]
    second_row = {value.type_id: value for value in second.rows}[100]

    assert first_row.required_quantity == second_row.required_quantity == 2561
    assert first_row.available_quantity == 5000
    assert second_row.available_quantity == 3000
    assert first_row.build_quantity == second_row.build_quantity == 0


def test_manual_acquired_does_not_fabricate_stock_quantity(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    plan = db.build_plan(100, 20, available_quantities={100: 7}, acquired_type_ids={100})
    row = {value.type_id: value for value in plan.rows}[100]

    assert row.required_quantity == 20
    assert row.available_quantity == 7
    assert row.build_quantity == 0


def test_inventory_resolver_returns_full_stock_not_demand_clipped(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)

    def available(_type_id: int, _recipe, _parents: tuple[int, ...]) -> int:  # type: ignore[no-untyped-def]
        return 64

    plan = db.build_plan(100, 20, available_quantity_resolver=available)
    row = {value.type_id: value for value in plan.rows}[100]
    assert row.available_quantity == 64
    assert row.build_quantity == 0


def test_esi_asset_cache_limit_is_visible_in_industrial_ui() -> None:
    widget = source("app/industry_widget.py")
    translations = source("app/translations_103.py")
    assert 'industrial_inventory_loaded_cache_notice' in widget
    assert 'industrial_refresh_assets_cache_tooltip' in widget
    assert "até 1 hora" in translations
    assert "up to 1 hour" in translations


def test_103_version_and_esi_scope_contract() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    assert "Base verificada:** PEARL 1.1.0" in scopes
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    assert "Base verificada:** PEARL 1.0.6" in scopes
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert "Total de scopes autenticados atualmente:** 14" in scopes
