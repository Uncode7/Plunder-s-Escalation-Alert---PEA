from __future__ import annotations

from pathlib import Path

from app.industry_data import ReprocessingSource
from app.industry_mining_logic import (
    AUTO_AVOID_FAMILIES,
    build_mining_plan,
    gas_decompression_efficiency,
    processing_skill_name,
    source_availability,
)
from app.translations_098 import OVERRIDES

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def ore(type_id: int, name: str, outputs: tuple[tuple[int, int], ...]) -> ReprocessingSource:
    family = next((value for value in ("Veldspar","Spodumain","Ducinium","Eifyrium","Mordunium","Ytirium","Pyroxeres","Bistot") if value.casefold() in name.casefold()), name)
    return ReprocessingSource(type_id, name, family, "Asteroid", "Materials / Ores", 100, 0.1, outputs)

def test_098_version_identity() -> None:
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

def test_border_a0_and_spodumain_are_reference_only_for_auto_planning() -> None:
    assert {"Ducinium", "Eifyrium", "Mordunium", "Ytirium", "Spodumain"} <= AUTO_AVOID_FAMILIES
    spod = ore(1, "Spodumain", ((34, 100000),))
    pyrox = ore(2, "Pyroxeres", ((34, 100),))
    plan = build_mining_plan({34: 100}, [spod, pyrox], {}, lambda _s: 1.0, material_kinds={34:"mineral"}, selected_space="null")
    assert any(row.name == "Pyroxeres" for row in plan.rows)
    assert not any(row.name == "Spodumain" for row in plan.rows)
    assert source_availability(spod, "null")[0] == "special"

def test_current_grouped_processing_skill_families_are_mapped() -> None:
    assert processing_skill_name(ore(1, "Ytirium", ((34,1),))) == "Coherent Ore Processing"
    assert processing_skill_name(ore(2, "Griemeer", ((34,1),))) == "Coherent Ore Processing"
    assert processing_skill_name(ore(3, "Hezorime", ((34,1),))) == "Complex Ore Processing"

def test_gas_decompression_efficiency_matches_structure_and_skill() -> None:
    assert gas_decompression_efficiency("npc", 0) == 0.80
    assert abs(gas_decompression_efficiency("athanor", 5) - 0.89) < 1e-9
    assert abs(gas_decompression_efficiency("tatara", 5) - 0.95) < 1e-9

def test_background_esi_refresh_keeps_progress_hidden_and_user_actions_show_it() -> None:
    mining = source("app/industry_mining_widget.py")
    production = source("app/industry_widget.py")
    assert "self.production.inventoryChanged.connect(self._background_inventory_changed)" in mining
    assert "refresh_from_production(show_progress=False)" in mining
    assert "last_plan_update_user_visible()" in mining
    assert "refresh_from_production(show_progress=True)" in mining
    assert "def refresh_inventory(self, *, user_visible: bool = True)" in production
    assert "self.calculate_plan(show_progress=bool(payload.get(\"user_visible\", False)))" in production

def test_mining_tables_are_taller_and_space_selector_is_readable() -> None:
    mining = source("app/industry_mining_widget.py")
    production = source("app/industry_widget.py")
    assert "self.space_combo.setMinimumWidth(330)" in mining
    assert "table.setMinimumHeight(460)" in mining
    assert "table.setMinimumHeight(460)" in production

def test_selected_variant_name_is_rendered_and_copy_is_multibuy_excel_compatible() -> None:
    mining = source("app/industry_mining_widget.py")
    production = source("app/industry_widget.py")
    assert "name = row.variant_name or row.name" in mining
    assert 'lines.append(f"{row.variant_name or row.name}\\t{int(row.mine_units)}")' in mining
    assert 'lines.append(f"{row.name}\\t{int(row.build_quantity)}")' in production

def test_gas_is_a_first_class_mining_resource_and_uses_decompression_skill() -> None:
    mining = source("app/industry_mining_widget.py")
    assert 'RESOURCE_ORDER = ("asteroid", "moon", "ice", "gas")' in mining
    assert 'type_id_by_name("Gas Decompression Efficiency")' in mining
    assert 'type_id_by_name(f"Compressed {name}")' in mining

def test_098_translation_overlay_has_identical_keys() -> None:
    assert set(OVERRIDES) == {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    keys = set(OVERRIDES["en"])
    assert len(keys) >= 7
    for values in OVERRIDES.values():
        assert set(values) == keys
