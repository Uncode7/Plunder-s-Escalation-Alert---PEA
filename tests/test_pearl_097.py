from __future__ import annotations

from pathlib import Path

from app.industry_data import ReprocessingSource
from app.industry_mining_logic import (
    build_mining_plan,
    classify_source,
    source_availability,
    source_family_name,
    variants_by_family,
)
from app.translations_097 import OVERRIDES

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def ore(type_id: int, name: str, group: str, outputs: tuple[tuple[int, int], ...]) -> ReprocessingSource:
    return ReprocessingSource(
        type_id=type_id,
        name=name,
        group_name=group,
        category_name="Asteroid",
        market_path="Materials / Ores",
        portion_size=100,
        volume=0.1,
        outputs=outputs,
    )


def test_097_version_identity() -> None:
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


def test_modules_and_charges_can_never_become_mining_sources() -> None:
    module = ReprocessingSource(
        type_id=10,
        name="Modulated Deep Core Strip Miner II",
        group_name="Strip Miner",
        category_name="Module",
        market_path="Ship Equipment / Mining Lasers",
        portion_size=1,
        volume=5.0,
        outputs=((34, 100),),
    )
    charge = ReprocessingSource(
        type_id=11,
        name="Mining Laser Efficiency Charge",
        group_name="Mining Laser Crystal",
        category_name="Charge",
        market_path="Ammunition & Charges / Mining Crystals",
        portion_size=1,
        volume=0.01,
        outputs=((34, 10),),
    )
    assert classify_source(module) == ""
    assert classify_source(charge) == ""
    assert not variants_by_family([module, charge])


def test_prismaticite_and_unrefined_mechanic_are_excluded() -> None:
    prismaticite = ore(20, "Prismaticite", "Prismaticite", ((34, 999),))
    unrefined = ore(21, "Unrefined Tritanium", "Unrefined Minerals", ((34, 999),))
    assert classify_source(prismaticite) == ""
    assert classify_source(unrefined) == ""


def test_mining_uses_resource_kind_instead_of_moon_ore_for_normal_minerals() -> None:
    veldspar = ore(1, "Veldspar", "Veldspar", ((34, 400),))
    coesite = ore(2, "Coesite", "Coesite", ((34, 5000), (16634, 75)))
    plan = build_mining_plan(
        {34: 800, 16634: 75},
        [veldspar, coesite],
        {},
        lambda _source: 1.0,
        material_kinds={34: "mineral", 16634: "moon"},
    )
    rows = {(row.resource_kind, row.name): row for row in plan.rows}
    assert ("asteroid", "Veldspar") in rows
    assert ("moon", "Coesite") in rows
    assert not plan.remaining_materials


def test_region_availability_and_variants_use_base_family() -> None:
    base = ore(1, "Veldspar", "Veldspar", ((34, 400),))
    rich = ore(2, "Dense Veldspar", "Veldspar", ((34, 440),))
    compressed = ore(3, "Compressed Veldspar", "Veldspar", ((34, 400),))
    assert source_family_name(rich) == "Veldspar"
    variants = variants_by_family([base, rich, compressed])["Veldspar"]
    assert {item.type_id for item in variants} == {1, 2, 3}
    assert source_availability(base, "high")[0] == "common"
    assert source_availability(base, "pochven")[0] == "external"


def test_selected_ore_variant_changes_required_units() -> None:
    base = ore(1, "Veldspar", "Veldspar", ((34, 400),))
    rich = ore(2, "Dense Veldspar", "Veldspar", ((34, 800),))
    base_plan = build_mining_plan({34: 800}, [base, rich], {}, lambda _source: 1.0, material_kinds={34: "mineral"})
    rich_plan = build_mining_plan(
        {34: 800}, [base, rich], {}, lambda _source: 1.0,
        material_kinds={34: "mineral"}, variant_overrides={"Veldspar": 2},
    )
    assert base_plan.rows[0].mine_units == 200
    assert rich_plan.rows[0].mine_units == 100
    assert rich_plan.rows[0].variant_name == "Dense Veldspar"


def test_production_quantity_does_not_recalculate_until_button_is_pressed() -> None:
    widget = source("app/industry_widget.py")
    assert "self.quantity_spin.valueChanged.connect(self._target_quantity_changed)" in widget
    assert "def _target_quantity_changed" in widget
    assert "self._mark_calculation_dirty()" in widget
    assert 'self.background_tasks.start(\n            "industry_plan"' in widget
    assert "self.selection_calculation_progress = QProgressBar()" in widget


def test_mining_calculation_is_background_and_has_progress() -> None:
    widget = source("app/industry_mining_widget.py")
    assert 'self.background_tasks.start(\n            "industry_mining_plan"' in widget
    assert "self.progress_bar = QProgressBar()" in widget
    assert "self._refresh_pending = True" in widget
    assert "cellDoubleClicked.connect" in widget


def test_favorites_have_dedicated_quick_selector_and_locations_persist_profiles() -> None:
    widget = source("app/industry_widget.py")
    assert "self.favorite_location_combo = NoWheelComboBox()" in widget
    assert "def _favorite_location_selected" in widget
    assert "def _ensure_location_station_profiles" in widget
    assert '"location_id": int(location_id)' in widget
    assert '"rigs": []' in widget
    assert "def _detect_location_structure_type" in widget


def test_097_translation_overlay_has_identical_keys() -> None:
    languages = {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    assert set(OVERRIDES) == languages
    expected = set(OVERRIDES["en"])
    assert len(expected) >= 30
    for language in languages:
        assert set(OVERRIDES[language]) == expected
