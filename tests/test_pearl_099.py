from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")

def test_099_version_identity() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    assert "user_agent(" in source("app/universe.py")
    assert "user_agent(" in source("app/killfeed.py")
    assert "user_agent(" in source("app/map_live_data.py")
    assert "PEARL 1.1.10" in source("build_exe.bat")

def test_all_industrial_comboboxes_are_wheel_safe() -> None:
    production = source("app/industry_widget.py")
    mining = source("app/industry_mining_widget.py")
    assert "from .ui_widgets import NoWheelComboBox" in production
    assert "event.ignore()" in source("app/ui_widgets.py")
    assert "QComboBox()" not in production
    assert "QComboBox()" not in mining
    assert "NoWheelComboBox()" in mining

def test_industrial_labels_distinguish_storage_and_production_locations() -> None:
    translations = source("app/translations_099.py")
    assert '"Local dos materiais/armazém:"' in translations
    assert '"Locais de produção/manufatura:"' in translations

def test_industrial_categories_have_clear_acquired_actions() -> None:
    production = source("app/industry_widget.py")
    assert "resource_clear_buttons" in production
    assert "construction_clear_buttons" in production
    assert "_clear_acquired_category" in production
    assert 'self.tr("industrial_clear_acquired_category")' in production

def test_mining_space_selector_has_dedicated_second_row_and_readable_width() -> None:
    mining = source("app/industry_mining_widget.py")
    assert "top_layout = QGridLayout(top)" in mining
    assert "self.space_combo.setMinimumWidth(330)" in mining
    assert "self.space_combo.setMinimumContentsLength(22)" in mining


def test_collection_restores_refined_minerals_and_feeds_mining_deficits() -> None:
    production = source("app/industry_widget.py")
    mining = source("app/industry_mining_widget.py")
    assert 'RESOURCE_ORDER = ("mineral", "moon", "ice", "gas", "pi", "exploration", "base")' in production
    assert 'row.process_code not in {"mineral", "moon", "ice", "gas"}' in mining
    assert 'values[int(row.type_id)] = int(row.build_quantity)' in mining


def test_full_chain_copy_is_next_to_base_copy_and_uses_multibuy_excel_lines() -> None:
    production = source("app/industry_widget.py")
    assert 'self.copy_base_button.clicked.connect(self._copy_all_base_resources)' in production
    assert 'self.copy_resource_window_button.clicked.connect(self._copy_full_production_chain)' in production
    assert 'top_grid.addWidget(self.copy_base_button, 0, 2)' in production
    assert 'top_grid.addWidget(self.copy_resource_window_button, 0, 3)' in production
    assert 'lines.append(f"{row.name}\\t{int(row.build_quantity)}")' in production
    assert 'self._resource_copy_text(self.RESOURCE_ORDER)' in production
    assert 'self._construction_copy_text(self.CONSTRUCTION_ORDER)' in production


def test_jita_estimate_uses_background_market_quotes() -> None:
    production = source("app/industry_widget.py")
    market = source("app/industry_market.py")
    assert 'JITA_44_STATION_ID = 60003760' in market
    assert 'https://market.fuzzwork.co.uk/aggregates/' in market
    assert 'self.background_tasks.start(' in production
    assert '"industry_jita_prices"' in production
    assert 'self._update_market_estimate(plan)' in production
