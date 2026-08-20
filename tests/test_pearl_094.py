from __future__ import annotations

from pathlib import Path

from app.industry_inventory import aggregate_all_locations, asset_root_location, build_location_quantities

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_094_version_identity() -> None:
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


def test_production_selector_is_detached_from_the_main_workspace() -> None:
    widget = source("app/industry_widget.py")
    assert "self.selection_dialog = QDialog(self)" in widget
    assert "self.select_item_button.clicked.connect(self._show_selection_dialog)" in widget
    assert "\n        root.addWidget(self.selection_group" not in widget
    assert "table.setMinimumHeight(460)" in widget
    assert "resource_hint_label" not in widget
    assert "construction_hint_label" not in widget
    assert "footer_label" not in widget


def test_used_by_is_compact_but_keeps_full_hover_text() -> None:
    widget = source("app/industry_widget.py")
    assert "CONSTRUCTION_USED_BY_COLUMN = 3" in widget
    assert "item.setToolTip(used_by)" in widget
    assert "table.setColumnWidth(2, 135)" in widget
    assert "table.setColumnWidth(3, 230)" in widget


def test_manual_acquired_marker_and_inventory_columns_exist() -> None:
    widget = source("app/industry_widget.py")
    assert '"industrial_col_acquired"' in widget
    assert '"industrial_col_owned"' in widget
    assert '"industrial_col_missing"' in widget
    assert "self._make_acquired_button(row.type_id, satisfied=satisfied)" in widget
    assert 'self.config.get("industry_acquired_items", {})' in widget


def test_nested_assets_are_grouped_by_real_root_location() -> None:
    assets = [
        {"item_id": 1, "type_id": 900, "quantity": 1, "location_id": 60003760, "location_type": "station"},
        {"item_id": 2, "type_id": 34, "quantity": 1000, "location_id": 1, "location_type": "item"},
        {"item_id": 3, "type_id": 35, "quantity": 250, "location_id": 60003760, "location_type": "station"},
        {"item_id": 4, "type_id": 34, "quantity": 500, "location_id": 1020000000001, "location_type": "other"},
    ]
    by_item = {int(item["item_id"]): item for item in assets}
    assert asset_root_location(assets[1], by_item) == (60003760, "station")
    quantities, types = build_location_quantities(assets)
    assert quantities[60003760][34] == 1000
    assert quantities[60003760][35] == 250
    assert quantities[1020000000001][34] == 500
    assert types[60003760] == "station"
    assert aggregate_all_locations(quantities)[34] == 1500


def test_industry_assets_use_one_explicit_esi_scope() -> None:
    settings = source("app/esi_settings.py")
    esi = source("app/esi.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    main = source("app/main_window.py")
    assert 'ASSET_ESI_SCOPE = "esi-assets.read_assets.v1"' in settings
    assert 'f"/characters/{character_id}/assets/"' in esi
    assert "esi-assets.read_assets.v1" in scopes
    assert "Total de scopes autenticados atualmente:** 14" in scopes
    assert "self.config, self.tr, self.background_tasks, self.esi_client, self" in main


def test_094_translation_overlay_has_identical_keys() -> None:
    from app.translations_094 import OVERRIDES

    languages = {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    assert set(OVERRIDES) == languages
    expected = set(OVERRIDES["en"])
    assert len(expected) == 19
    for language in languages:
        assert set(OVERRIDES[language]) == expected
