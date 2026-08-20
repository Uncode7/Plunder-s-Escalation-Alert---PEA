from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_093_version_identity() -> None:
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


def test_production_ui_splits_base_resources_from_construction() -> None:
    widget = source("app/industry_widget.py")
    assert 'RESOURCE_ORDER = ("mineral", "moon", "ice", "gas", "pi", "exploration", "base")' in widget
    assert 'row.process_code not in {"mineral", "moon", "ice", "gas"}' in source("app/industry_mining_widget.py")
    assert 'CONSTRUCTION_ORDER = ("manufacturing", "reaction")' in widget
    assert 'self.result_tabs.addTab(self.resource_page, "")' in widget
    assert 'self.result_tabs.addTab(self.construction_page, "")' in widget
    assert 'row.runs is None and row.process_code == code' in widget
    assert 'row.runs is not None and row.process_code == code' in widget


def test_base_copy_contains_only_terminal_inputs_and_category_copy_exists() -> None:
    widget = source("app/industry_widget.py")
    assert 'self.copy_base_button.clicked.connect(self._copy_all_base_resources)' in widget
    assert 'self.copy_resource_window_button.clicked.connect(self._copy_full_production_chain)' in widget
    assert 'self._resource_copy_text(self.RESOURCE_ORDER)' in widget
    assert 'self._copy_resource_category(value)' in widget
    assert 'self._copy_construction_category(value)' in widget
    assert 'self._construction_copy_text(self.CONSTRUCTION_ORDER)' in widget


def test_construction_view_keeps_runs_surplus_and_editable_me() -> None:
    widget = source("app/industry_widget.py")
    for key in (
        "industrial_col_required",
        "industrial_col_runs",
        "industrial_col_output_run",
        "industrial_col_produced",
        "industrial_col_surplus",
        "industrial_col_me",
    ):
        assert key in widget
    assert "row.activity_id == MANUFACTURING_ACTIVITY_ID" in widget
    assert "overrides[str(type_id)] = int(value)" in widget


def test_093_translation_overlay_has_identical_keys() -> None:
    from app.translations_093 import OVERRIDES

    languages = {"en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"}
    assert set(OVERRIDES) == languages
    expected = set(OVERRIDES["en"])
    assert len(expected) >= 20
    for language in languages:
        assert set(OVERRIDES[language]) == expected
