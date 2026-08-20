from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from app.esi_settings import BLUEPRINT_ESI_SCOPE, ESI_SCOPES, INDUSTRY_JOBS_ESI_SCOPE
from app.industry_cost import NPC_FACILITY_TAX_PCT, SCC_SURCHARGE_PCT, industry_job_installation_fee
from app.industry_mining_logic import reprocessing_yield
from app.industry_profiles import (
    RIG_PRESETS,
    activity_reductions,
    normalize_station_profile,
    official_structure_bonus,
    reprocessing_parameters,
    structure_bonus,
)

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_100_identity_and_industry_scopes() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert len(ESI_SCOPES) == 14
    assert BLUEPRINT_ESI_SCOPE == "esi-characters.read_blueprints.v1"
    assert INDUSTRY_JOBS_ESI_SCOPE == "esi-industry.read_character_jobs.v1"
    scopes_doc = source("PEARL-ESI-SCOPES.md")
    assert "Total de scopes autenticados atualmente:** 14" in scopes_doc
    assert "PEARL 1.0.0" in scopes_doc


def test_t2_structure_rigs_use_current_t2_values() -> None:
    l_t1 = RIG_PRESETS["l-equipment-i"]
    l_t2 = RIG_PRESETS["l-equipment-ii"]
    assert l_t1["manufacturing_material_pct"] == 2.0
    assert l_t1["manufacturing_time_pct"] == 20.0
    assert l_t2["manufacturing_material_pct"] == 2.4
    assert l_t2["manufacturing_time_pct"] == 24.0
    assert l_t2["tech_level"] == 2
    assert RIG_PRESETS["l-reprocessing-i"]["reprocessing_flat_pct"] == 1.0
    assert RIG_PRESETS["l-reprocessing-ii"]["reprocessing_flat_pct"] == 3.0


def test_nullsec_t2_manufacturing_rig_applies_security_multiplier_once() -> None:
    profile = normalize_station_profile({
        "structure_type": "azbel",
        "security_band": "null",
        "rigs": [{"preset_id": "l-equipment-ii"}],
    })
    # Azbel role bonus + L-set T2 null multiplier (2.4*2.1 / 24*2.1).
    product = SimpleNamespace(market_path="Ship Equipment > Modules", group_name="Module", category_name="Module", meta_group_id=1)
    material = activity_reductions(profile, "manufacturing_material", product)
    time_values = activity_reductions(profile, "manufacturing_time", product)
    assert material == (1.0, 5.04)
    assert time_values[0] == 20.0
    assert round(time_values[1], 6) == 50.4


def test_station_official_values_can_be_overridden_and_restored() -> None:
    profile = normalize_station_profile({
        "structure_type": "tatara",
        "manual_bonus_override": True,
        "custom_reaction_time_pct": 27.5,
        "custom_reprocessing_role_pct": 6.0,
    })
    assert structure_bonus(profile, "reaction_time_pct") == 27.5
    assert structure_bonus(profile, "reprocessing_role_pct") == 6.0
    assert official_structure_bonus(profile, "reaction_time_pct") == 25.0
    assert official_structure_bonus(profile, "reprocessing_role_pct") == 5.5


def test_t2_tatara_reprocessing_formula_reaches_expected_perfect_yield() -> None:
    profile = normalize_station_profile({
        "structure_type": "tatara",
        "security_band": "null",
        "rigs": [{"preset_id": "l-reprocessing-ii"}],
        "implant_reprocessing_yield_pct": 4.0,
    })
    params = reprocessing_parameters(profile)
    value = reprocessing_yield(
        base_pct=float(params["base_pct"]),
        rig_modifier_pct=float(params["rig_modifier_pct"]),
        security_multiplier=float(params["security_multiplier"]),
        structure_modifier=float(params["structure_modifier"]),
        reprocessing_level=5,
        efficiency_level=5,
        ore_processing_level=5,
        implant_modifier=float(params["implant_modifier"]),
    )
    assert round(value * 100.0, 2) == 90.63


def test_industry_job_cost_formula_separates_structure_and_taxes() -> None:
    assert SCC_SURCHARGE_PCT == 4.0
    assert NPC_FACILITY_TAX_PCT == 0.25
    result = industry_job_installation_fee(
        100_000_000,
        0.02,
        structure_cost_reduction_pct=5.0,
        facility_tax_pct=1.0,
    )
    expected = 100_000_000 * ((0.02 * 0.95) + 0.01 + 0.04)
    assert result.total == expected


def test_industry_dialogs_are_modeless_for_preview_interop() -> None:
    production = source("app/industry_widget.py")
    mining = source("app/industry_mining_widget.py")
    assert "dialog.setModal(False)" in production
    assert "self.selection_dialog.setModal(False)" in production
    assert ".exec()" not in production.replace("QDialog.exec() previously", "")
    assert ".exec()" not in mining


<<<<<<< HEAD
def test_preview_switch_is_one_verified_input_transaction() -> None:
    preview = source("app/preview_tool.py")
    activate = preview[preview.index("    def activate_window("):preview.index("    @staticmethod\n    def minimize_window", preview.index("    def activate_window("))]
    assert activate.index("user32.AttachThreadInput") < activate.index("SetForegroundWindow(target)")
    assert "SetActiveWindow(target)" in activate
    assert "SetFocus(preferred_focus)" in activate
    assert "GetGUIThreadInfo(target_thread" in activate
    assert "foreground_after_fast" not in activate
    assert "time.sleep(" not in activate
    display_block = preview[preview.index("class PreviewDisplay"):preview.index("class PreviewManager")]
    assert "self.activated.emit(int(self.client.hwnd))" in display_block
    mouse_block = display_block[display_block.index("def mousePressEvent"):display_block.index("def mouseMoveEvent")]
    assert "minimize_window" not in mouse_block
    assert "event.modifiers()" not in mouse_block
    assert "QApplication.keyboardModifiers()" not in preview
=======
def test_preview_fast_path_keeps_old_attach_sequence_as_fallback() -> None:
    preview = source("app/preview_tool.py")
    activate = preview[preview.index("    def activate_window("):preview.index("    @staticmethod\n    def minimize_window", preview.index("    def activate_window("))]
    assert activate.index("SetForegroundWindow(target)") < activate.index("user32.AttachThreadInput")
    assert 'details["fallback_used"] = True' in activate
    assert "foreground_after_fast" in activate
    assert "WindowsApi.root_window(foreground_after_fast)" in activate
    display_block = preview[preview.index("class PreviewDisplay"):preview.index("class PreviewManager")]
    assert "self.activated.emit(int(self.client.hwnd))" in display_block
    # Ctrl+left must no longer minimize the client.
    mouse_block = display_block[display_block.index("def mousePressEvent"):display_block.index("def mouseMoveEvent")]
    assert "minimize_window" not in mouse_block
    assert '"modifiers": modifier_text' in preview
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert '"source": str(source or "unknown")' in preview


def test_unchanged_automatic_locations_do_not_rebuild_every_ui() -> None:
    main = source("app/main_window.py")
    assert "if state_changed:" in main
    assert "self.location_ui_buffer_timer.start()" in main
    assert "elif not automatic:" in main
    assert '"automatic": bool(automatic)' in main


def test_category_locations_are_physical_warehouses_and_logistics_exist() -> None:
    production = source("app/industry_widget.py")
    assert "def _station_location_id" in production
    assert "industrialStationLabel" in production
    assert "_last_plan_station_locations" in production
    assert "def _render_logistics" in production
    assert "industrial_logistics_source_stock" in production
    assert "industrial_logistics_source_job" in production
    assert "industrial_logistics_source_planned" in production


def test_blueprints_and_jobs_feed_the_industrialist_plan() -> None:
    production = source("app/industry_widget.py")
    esi = source("app/esi.py")
    assert "character_blueprints" in esi
    assert "character_industry_jobs" in esi
    assert "blueprint_efficiency_resolver=blueprint_efficiency" in production
    assert "_build_incoming_job_quantities" in production
    assert "incoming_snapshot" in production
    assert 'self.tr("industrial_scope_industry_relogin"' in production




def test_rig_scopes_do_not_leak_between_industry_families() -> None:
    capital_ship = SimpleNamespace(market_path="Ships > Capital Ships", group_name="Dreadnought", category_name="Ship", meta_group_id=1)
    capital_component = SimpleNamespace(market_path="Manufacture & Research > Components > Capital Components", group_name="Capital Construction Components", category_name="Commodity", meta_group_id=None)
    module = SimpleNamespace(market_path="Ship Equipment > Modules", group_name="Module", category_name="Module", meta_group_id=1)

    capital_rig = normalize_station_profile({"structure_type": "azbel", "security_band": "high", "rigs": [{"preset_id": "l-capital-ship-i"}]})
    assert activity_reductions(capital_rig, "manufacturing_material", capital_ship) == (1.0, 2.0)
    assert activity_reductions(capital_rig, "manufacturing_material", module) == (1.0,)

    component_rig = normalize_station_profile({"structure_type": "azbel", "security_band": "high", "rigs": [{"preset_id": "l-basic-capital-component-i"}]})
    assert activity_reductions(component_rig, "manufacturing_material", capital_component) == (1.0, 2.0)

    advanced_rig = normalize_station_profile({"structure_type": "azbel", "security_band": "high", "rigs": [{"preset_id": "l-advanced-component-i"}]})
    assert activity_reductions(advanced_rig, "manufacturing_material", capital_component) == (1.0,)

    xl_equipment = normalize_station_profile({"structure_type": "sotiyo", "security_band": "high", "rigs": [{"preset_id": "xl-equipment-i"}]})
    assert activity_reductions(xl_equipment, "manufacturing_material", module) == (1.0, 2.0)

def test_citadels_are_recognized_as_physical_industry_profiles() -> None:
    from app.industry_profiles import STRUCTURE_PRESETS, compatible_rig_presets

    assert STRUCTURE_PRESETS["astrahus"]["rig_size"] == "medium"
    assert STRUCTURE_PRESETS["fortizar"]["rig_size"] == "large"
    assert STRUCTURE_PRESETS["keepstar"]["rig_size"] == "x-large"
    assert STRUCTURE_PRESETS["fortizar"]["manufacturing_material_pct"] == 0.0
    assert any(key.startswith("l-") for key, _value in compatible_rig_presets("fortizar"))
    detection = source("app/industry_widget.py")
    for structure in ("astrahus", "fortizar", "keepstar"):
        assert f'"{structure}"' in detection

def test_market_estimate_has_material_jobs_cash_sale_and_gross() -> None:
    from app.translations_100 import OVERRIDES

    expected = {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    assert set(OVERRIDES) == expected
    keyset = set(OVERRIDES["en"])
    for locale in expected:
        assert set(OVERRIDES[locale]) == keyset
        text = OVERRIDES[locale]["industrial_market_summary"]
        for field in ("{cost}", "{jobs}", "{cash}", "{sale}", "{sign}", "{margin}"):
            assert field in text
    widget = source("app/industry_widget.py")
    assert "industry_job_installation_fee" in widget
    assert "market_adjusted_prices" in widget
    assert "industry_system_cost_indices" in widget
