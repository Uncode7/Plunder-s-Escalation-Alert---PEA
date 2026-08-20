from __future__ import annotations

from pathlib import Path

from app.industry_profiles import STRUCTURE_PRESETS, activity_reductions, normalize_station_profile
from app.translations import TRANSLATIONS

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_095_version_identity() -> None:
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


def test_station_profiles_cover_manufacturing_reactions_and_future_reprocessing() -> None:
    assert STRUCTURE_PRESETS["sotiyo"]["manufacturing_material_pct"] == 1.0
    assert STRUCTURE_PRESETS["sotiyo"]["manufacturing_time_pct"] == 30.0
    assert STRUCTURE_PRESETS["athanor"]["reaction_time_pct"] == 0.0
    assert STRUCTURE_PRESETS["tatara"]["reaction_time_pct"] == 25.0
    assert STRUCTURE_PRESETS["tatara"]["reprocessing_role_pct"] == 5.5

    profile = normalize_station_profile({
        "structure_type": "sotiyo",
        "implant_manufacturing_time_pct": 3,
        "rigs": [{"manufacturing_material_pct": 2, "manufacturing_time_pct": 4}],
    })
    assert activity_reductions(profile, "manufacturing_material") == (1.0, 2.0)
    assert activity_reductions(profile, "manufacturing_time") == (30.0, 4.0, 3.0)


def test_skills_endpoint_and_scope_are_present() -> None:
    settings = source("app/esi_settings.py")
    esi = source("app/esi.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    assert 'SKILL_ESI_SCOPE = "esi-skills.read_skills.v1"' in settings
    assert 'f"{ESI_BASE_URL}/characters/{character_id}/skills/"' in esi
    assert "esi-skills.read_skills.v1" in scopes
    assert "Total de scopes autenticados atualmente:** 14" in scopes


def test_production_workspace_has_wide_inventory_location_favorites_and_station_profiles() -> None:
    widget = source("app/industry_widget.py")
    assert "self.inventory_location_combo.setMinimumWidth(360)" in widget
    assert "self.manufacturing_character_combo.setMinimumWidth(520)" in widget
    assert "self.favorite_location_button" in widget
    assert "industry_favorite_locations" in widget
    assert "self.default_station_combo" in widget
    assert "self.station_profiles_button" in widget
    assert "station_combo = NoWheelComboBox()" in widget
    assert "self.construction_groups[code] = (box, table, copy_button, station_combo)" in widget


def test_inventory_and_manual_acquired_state_feed_the_recursive_plan() -> None:
    widget = source("app/industry_widget.py")
    data = source("app/industry_data.py")
    assert "available = aggregate_all_locations" in widget
    assert "available_quantity_resolver=available_for" in widget
    assert "acquired_type_ids=acquired" in widget
    assert "build_required = max(0, gross_required - supplied(type_id, gross_required, recipe))" in data
    assert "if required_runs <= previous_runs:" in data
    assert "self._queue_calculation()" in widget


def test_acquired_rows_have_visible_state_and_missing_quantity_controls_the_plus_marker() -> None:
    widget = source("app/industry_widget.py")
    assert 'button.setText("✓" if (manual or satisfied) else "+")' in widget
    assert "item.setBackground(brush)" in widget
    assert "row.build_quantity" in widget


def test_blueprint_me_te_time_is_compact_and_station_is_category_level() -> None:
    widget = source("app/industry_widget.py")
    assert '"industrial_col_me_te"' in widget
    assert '"industrial_col_time"' in widget
    assert '"industrial_col_station"' not in widget
    assert "self.CONSTRUCTION_ME_TE_COLUMN" in widget
    assert "_construction_cell_double_clicked" in widget
    assert "te_overrides=te_overrides" in widget
    assert "manufacturing_time_reductions=" in widget
    assert "reaction_time_reductions=" in widget


def test_industry_sde_v3_persists_activity_times_and_reprocessing_outputs() -> None:
    data = source("app/industry_data.py")
    assert '"industryActivity": "industryActivity.csv"' in data
    assert "CREATE TABLE activity_times" in data
    assert 'row[0] == "pearl-industry-sde-v3"' in data
    assert "CREATE TABLE reprocessing_outputs" in data
    assert '"invTypeMaterials": "invTypeMaterials.csv"' in data


def test_095_translation_overlay_has_identical_keysets() -> None:
    from app.translations_095 import OVERRIDES

    languages = {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    assert set(OVERRIDES) == languages
    expected = set(OVERRIDES["en"])
    assert len(expected) >= 30
    for language in languages:
        assert set(OVERRIDES[language]) == expected
    all_keys = set(TRANSLATIONS["en"])
    for language in languages:
        assert set(TRANSLATIONS[language]) == all_keys
