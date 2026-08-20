from __future__ import annotations

import bz2
import csv
from pathlib import Path

from app.industry_data import (
    IndustryDatabase,
    build_industry_database_from_files,
    material_quantity_for_runs,
)

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _bz2_csv(path: Path, headers: list[str], rows: list[list[object]]) -> None:
    with bz2.open(path, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)


def _industry_fixture(tmp_path: Path) -> IndustryDatabase:
    files: dict[str, Path] = {}
    files["invTypes"] = tmp_path / "invTypes.csv.bz2"
    _bz2_csv(
        files["invTypes"],
        ["typeID", "groupID", "typeName", "published", "marketGroupID", "portionSize", "volume"],
        [
            [100, 10, "Test HAC", 1, 100, "", ""],
            [101, 20, "Component A", 1, 200, "", ""],
            [102, 20, "Component B", 1, 200, "", ""],
            [103, 30, "Reaction X", 1, 300, "", ""],
            [104, 40, "Tritanium", 1, 400, "", ""],
            [105, 50, "Planetary Widget", 1, 500, "", ""],
            [106, 60, "Cobalt", 1, 600, "", ""],
            [200, 70, "Test HAC Blueprint", 1, None, "", ""],
            [201, 70, "Component A Blueprint", 1, None, "", ""],
            [202, 70, "Component B Blueprint", 1, None, "", ""],
            [203, 70, "Reaction X Formula", 1, None, "", ""],
            [300, 80, "Veldspar", 1, 700, 100, 0.1],
        ],
    )
    files["invGroups"] = tmp_path / "invGroups.csv.bz2"
    _bz2_csv(
        files["invGroups"],
        ["groupID", "categoryID", "groupName", "published"],
        [
            [10, 6, "Heavy Assault Cruisers", 1],
            [20, 9, "Construction Components", 1],
            [30, 9, "Reaction Materials", 1],
            [40, 4, "Minerals", 1],
            [50, 4, "Planetary Commodities", 1],
            [60, 4, "Moon Materials", 1],
            [70, 9, "Blueprint", 1],
            [80, 25, "Veldspar", 1],
        ],
    )
    files["invCategories"] = tmp_path / "invCategories.csv.bz2"
    _bz2_csv(
        files["invCategories"],
        ["categoryID", "categoryName", "published"],
        [[6, "Ship", 1], [9, "Blueprint", 1], [4, "Material", 1], [25, "Asteroid", 1]],
    )
    files["invMarketGroups"] = tmp_path / "invMarketGroups.csv.bz2"
    _bz2_csv(
        files["invMarketGroups"],
        ["marketGroupID", "parentGroupID", "marketGroupName"],
        [
            [1, None, "Ships"],
            [100, 1, "Heavy Assault Cruisers"],
            [2, None, "Manufacture & Research"],
            [20, 2, "Materials"],
            [200, 20, "Components"],
            [300, 20, "Reaction Materials"],
            [400, 20, "Minerals"],
            [30, 20, "Planetary Materials"],
            [500, 30, "Advanced Commodities"],
            [40, 20, "Moon Materials"],
            [600, 40, "Raw Moon Materials"],
            [700, 20, "Standard Ores"],
        ],
    )
    files["invMetaTypes"] = tmp_path / "invMetaTypes.csv.bz2"
    _bz2_csv(
        files["invMetaTypes"],
        ["typeID", "parentTypeID", "metaGroupID"],
        [[100, 99, 2]],
    )
    files["industryActivity"] = tmp_path / "industryActivity.csv.bz2"
    _bz2_csv(
        files["industryActivity"],
        ["typeID", "activityID", "time"],
        [
            [200, 1, 1000],
            [201, 1, 100],
            [202, 1, 100],
            [203, 11, 60],
        ],
    )
    files["industryActivityProducts"] = tmp_path / "industryActivityProducts.csv.bz2"
    _bz2_csv(
        files["industryActivityProducts"],
        ["typeID", "activityID", "productTypeID", "quantity"],
        [
            [200, 1, 100, 1],
            [201, 1, 101, 1],
            [202, 1, 102, 1],
            [203, 11, 103, 5],
        ],
    )
    files["industryActivityMaterials"] = tmp_path / "industryActivityMaterials.csv.bz2"
    _bz2_csv(
        files["industryActivityMaterials"],
        ["typeID", "activityID", "materialTypeID", "quantity"],
        [
            [200, 1, 101, 3],
            [200, 1, 102, 2],
            [200, 1, 105, 1],
            [201, 1, 103, 4],
            [201, 1, 104, 10],
            [202, 1, 103, 1],
            [203, 11, 106, 2],
        ],
    )
    files["invTypeMaterials"] = tmp_path / "invTypeMaterials.csv.bz2"
    _bz2_csv(
        files["invTypeMaterials"],
        ["typeID", "materialTypeID", "quantity"],
        [[300, 104, 400]],
    )
    db_path = tmp_path / "industry.sqlite"
    build_industry_database_from_files(files, db_path, downloaded_at=1234.0)
    return IndustryDatabase(db_path)


def test_091_version_identity() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_material_efficiency_rounds_after_complete_job_runs() -> None:
    assert material_quantity_for_runs(31, 1, 2) == 31
    assert material_quantity_for_runs(31, 100, 2) == 3038
    assert material_quantity_for_runs(1, 10, 10) == 10


def test_recursive_plan_aggregates_shared_intermediate_before_rounding_runs(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    plan = db.build_plan(100, 2, default_me=10)
    rows = {row.type_id: row for row in plan.rows}

    # Tech II defaults to ME 2 until the user edits that blueprint row.
    assert rows[100].material_efficiency == 2
    assert rows[100].runs == 2
    assert rows[101].required_quantity == 6
    assert rows[102].required_quantity == 4
    assert rows[105].required_quantity == 2
    assert rows[105].process_code == "pi"

    # Reaction X is shared by both components. Its demand is aggregated to 26
    # before converting to runs, so 6 reaction runs produce 30 with 4 surplus.
    assert rows[103].required_quantity == 26
    assert rows[103].runs == 6
    assert rows[103].output_per_run == 5
    assert rows[103].produced_quantity == 30
    assert rows[103].surplus_quantity == 4
    assert set(rows[103].parents) == {"Component A", "Component B"}
    assert rows[106].required_quantity == 12
    assert rows[106].process_code == "moon"


def test_me_override_changes_only_the_selected_blueprint(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    plan = db.build_plan(100, 2, default_me=10, me_overrides={101: 0})
    rows = {row.type_id: row for row in plan.rows}
    assert rows[101].material_efficiency == 0
    assert rows[100].material_efficiency == 2
    assert rows[103].required_quantity == 28


def test_market_group_selection_uses_game_like_hierarchy_and_search(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    groups = db.market_groups_with_products()
    paths = {group_id: path for group_id, path, _count in groups}
    assert paths[100] == "Ships > Heavy Assault Cruisers"
    products = db.products_for_market_group(100)
    assert [product.name for product in products] == ["Test HAC"]
    assert [product.name for product in db.search_products("HAC")] == ["Test HAC"]


def test_industrial_production_page_uses_network_sde_cache_not_bundled_full_catalog() -> None:
    main = source("app/main_window.py")
    widget = source("app/industry_widget.py")
    data = source("app/industry_data.py")
    spec = source("PEARL.spec")
    assert "IndustryProductionWidget" in main
    assert "self.industrial_production_page = IndustryProductionWidget(" in main
    assert "https://www.fuzzwork.co.uk/dump/latest" in data
    assert '"industryActivity": "industryActivity.csv"' in data
    assert '"industryActivityProducts": "industryActivityProducts.csv"' in data
    assert '"industryActivityMaterials": "industryActivityMaterials.csv"' in data
    assert "industry.sqlite" in data
    assert "/dump/latest/csv/" in data
    assert ".csv.bz2" in data  # legacy fallback remains available
    assert "search_products(text, limit=80)" in widget
    assert "industryActivityMaterials" not in spec


def test_091_translation_overlay_has_identical_keys() -> None:
    from app.translations_091 import OVERRIDES

    languages = {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    assert set(OVERRIDES) == languages
    expected = set(OVERRIDES["en"])
    assert len(expected) >= 40
    for language in languages:
        assert set(OVERRIDES[language]) == expected


def test_inventory_prunes_a_fully_acquired_intermediate_branch(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    plan = db.build_plan(100, 1, default_me=10, available_quantities={101: 3})
    rows = {row.type_id: row for row in plan.rows}

    assert rows[101].required_quantity == 3
    assert rows[101].available_quantity == 3
    assert rows[101].build_quantity == 0
    assert rows[101].runs == 0
    # Component A's exclusive mineral branch disappears completely.
    assert 104 not in rows
    # Reaction X remains only because Component B still needs it.
    assert rows[103].required_quantity == 2
    assert rows[103].runs == 1
    assert rows[106].required_quantity == 2


def test_manual_acquired_intermediate_prunes_its_children(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    plan = db.build_plan(100, 1, default_me=10, acquired_type_ids={101})
    rows = {row.type_id: row for row in plan.rows}
    assert rows[101].build_quantity == 0
    assert rows[101].runs == 0
    assert 104 not in rows
    assert rows[103].required_quantity == 2


def test_partial_inventory_reduces_only_the_missing_intermediate_subtree(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    plan = db.build_plan(100, 1, default_me=10, available_quantities={101: 1})
    rows = {row.type_id: row for row in plan.rows}
    assert rows[101].required_quantity == 3
    assert rows[101].available_quantity == 1
    assert rows[101].build_quantity == 2
    assert rows[101].runs == 2
    assert rows[104].required_quantity == 18
    # 8 Reaction X for Component A + 2 for Component B.
    assert rows[103].required_quantity == 10
    assert rows[103].runs == 2


def test_station_material_reduction_and_time_efficiency_are_applied(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    plan = db.build_plan(
        100,
        1,
        default_me=0,
        default_te=20,
        manufacturing_material_reductions=(1.0,),
        manufacturing_time_reductions=(20.0,),
    )
    rows = {row.type_id: row for row in plan.rows}
    # The T2 root defaults to ME2/TE4 and uses the station reductions.
    assert rows[100].material_efficiency == 2
    assert rows[100].time_efficiency == 4
    assert rows[100].base_time_seconds == 1000
    assert rows[100].effective_time_seconds == 768


def test_time_formula_uses_te_and_multiplicative_reductions() -> None:
    from app.industry_data import production_time_for_runs

    assert production_time_for_runs(1000, 1, 20, ()) == 800
    assert production_time_for_runs(1000, 1, 20, (20,)) == 640
    assert production_time_for_runs(1000, 2, 20, (20, 10)) == 1152


def test_reprocessing_sources_are_loaded_from_inv_type_materials(tmp_path: Path) -> None:
    db = _industry_fixture(tmp_path)
    sources = db.reprocessing_sources_for_materials({104})
    veldspar = next(source for source in sources if source.type_id == 300)
    assert veldspar.name == "Veldspar"
    assert veldspar.portion_size == 100
    assert veldspar.volume == 0.1
    assert veldspar.outputs == ((104, 400),)
