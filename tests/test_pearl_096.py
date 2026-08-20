from __future__ import annotations

from pathlib import Path

from app.industry_data import ReprocessingSource
from app.industry_mining_logic import build_mining_plan, processing_skill_name, reprocessing_yield
from app.industry_profiles import RIG_PRESETS, default_station_profiles
from app.translations_096 import OVERRIDES

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_096_version_identity() -> None:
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


def test_production_tables_are_compact_resizable_and_me_te_is_one_column() -> None:
    widget = source("app/industry_widget.py")
    assert '"industrial_col_me_te"' in widget
    assert '"industrial_col_station"' not in widget
    assert "QHeaderView.ResizeMode.Interactive" in widget
    assert "item.setToolTip(used_by)" in widget
    assert "_construction_cell_double_clicked" in widget
    assert 'f"{int(row.material_efficiency or 0)}/{int(row.time_efficiency or 0)}"' in widget


def test_station_presets_ship_with_useful_t1_rigs_and_rig_picker() -> None:
    profiles = {str(profile["id"]): profile for profile in default_station_profiles()}
    assert {"sotiyo-t1", "azbel-t1", "raitaru-t1", "tatara-t1", "athanor-t1"} <= set(profiles)
    assert len(profiles["sotiyo-t1"]["rigs"]) == 3
    assert profiles["tatara-t1"]["rigs"]
    assert "xl-ship-i" in RIG_PRESETS
    widget = source("app/industry_widget.py")
    assert "compatible_rig_presets" in widget
    assert "industrial_rig_preset" in widget
    assert "preset_combo = NoWheelComboBox()" in widget


def test_industrial_works_auto_refreshes_assets_once_on_entry() -> None:
    main = source("app/main_window.py")
    widget = source("app/industry_widget.py")
    assert "self.industrial_production_page.on_industrial_works_activated" in main
    assert "QTimer.singleShot(80, lambda: self.refresh_inventory(user_visible=False))" in widget
    assert 'self.refresh_inventory_button.setText("↻ " + self.tr("industrial_refresh_assets_short"))' in widget
    assert "self.manufacturing_character_combo.setMinimumWidth(520)" in widget


def test_reprocessing_yield_uses_station_rig_skills_and_implant_multiplicatively() -> None:
    value = reprocessing_yield(
        base_pct=50,
        rig_modifier_pct=1,
        security_multiplier=1.12,
        structure_modifier=0.055,
        reprocessing_level=5,
        efficiency_level=5,
        ore_processing_level=5,
        implant_modifier=0.04,
    )
    assert 0.87 < value < 0.88


def test_mining_plan_deducts_raw_inventory_before_new_mining() -> None:
    veldspar = ReprocessingSource(
        type_id=1,
        name="Veldspar",
        group_name="Veldspar",
        category_name="Asteroid",
        market_path="Standard Ores",
        portion_size=100,
        volume=0.1,
        outputs=((34, 400),),
    )
    plan = build_mining_plan({34: 1000}, [veldspar], {1: 200}, lambda _source: 0.5)
    assert not plan.remaining_materials
    assert len(plan.rows) == 1
    row = plan.rows[0]
    assert row.used_owned_units == 200
    assert row.mine_units == 300
    assert processing_skill_name(veldspar) == "Simple Ore Processing"


def test_mining_widget_consumes_only_mineral_moon_and_ice_leaves() -> None:
    mining = source("app/industry_mining_widget.py")
    main = source("app/main_window.py")
    assert 'row.process_code not in {"mineral", "moon", "ice", "gas"}' in mining
    assert "reprocessing_sources_for_materials" in mining
    assert "self.production.current_inventory_quantities()" in mining
    assert "IndustryMiningWidget" in main


def test_096_translation_overlay_has_identical_keys() -> None:
    languages = {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    assert set(OVERRIDES) == languages
    expected = set(OVERRIDES["en"])
    assert len(expected) >= 35
    for language in languages:
        assert set(OVERRIDES[language]) == expected
