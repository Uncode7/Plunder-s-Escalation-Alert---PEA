from __future__ import annotations

import threading
import time

import pytest
from pathlib import Path
from types import SimpleNamespace

from app.industry_data import ReprocessingSource
from app.industry_mining_logic import build_mining_plan, gas_decompression_efficiency
from app.preview_client_watcher import PreviewClientWatcher
from app.translations import LANGUAGE_OPTIONS, TRANSLATIONS

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_118_release_identity_and_scope_contract() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    scopes = source("PEARL-ESI-SCOPES.md")
    assert "**Base verificada:** PEARL 1.1.10" in scopes
    assert "**Total de scopes autenticados atualmente:** 14" in scopes
    assert "esi-assets.read_assets.v1" in scopes


def test_118_industry_calculate_survives_sde_refresh_in_one_click() -> None:
    industry = source("app/industry_widget.py")
    assert "self.calculate_button.clicked.connect(self._calculate_requested)" in industry
    assert "def _capture_sde_selection" in industry
    assert "def _restore_sde_selection" in industry
    assert "self._pending_sde_calculation = snapshot" in industry
    assert "selection = self._sde_selection_snapshot" in industry
    assert "pending = self._pending_sde_calculation" in industry
    assert "self._restore_sde_selection(selection)" in industry
    assert "self._restore_sde_selection(pending)" in industry
    assert 'self.search_edit.setText(search)' in industry
    assert "QTimer.singleShot(0, lambda: self.calculate_plan" in industry


def test_118_preview_transient_foreground_zero_does_not_clear_visual_state() -> None:
    preview = source("app/preview_tool.py")
    assert "def _effective_foreground" in preview
    assert "if not raw_foreground:" in preview
    assert "keep current previews" in preview
    assert "display.ensure_thumbnail(force=False)" in preview
    assert "self.update_failures >= 3" in preview
    assert "QTimer.singleShot(24, self._retry_thumbnail_update)" in preview
    forbidden = (
        "AttachThreadInput(",
        "SetActiveWindow(",
        "SetFocus(",
        "BringWindowToTop(",
        "SendInput(",
        "keybd_event(",
    )
    for token in forbidden:
        assert token not in preview


def test_118_preview_client_watcher_detects_new_clients_off_qt_path() -> None:
    changed = threading.Event()
    state = {
        "clients": [SimpleNamespace(hwnd=100, pid=10, title="EVE - Alpha", character="Alpha")]
    }

    watcher = PreviewClientWatcher(
        enumerate_clients=lambda: list(state["clients"]),
        on_change=changed.set,
        interval_seconds=0.25,
    )
    try:
        # First sample establishes the baseline and must not notify.
        time.sleep(0.30)
        assert not changed.is_set()
        state["clients"].append(
            SimpleNamespace(hwnd=200, pid=20, title="EVE - Bravo", character="Bravo")
        )
        assert changed.wait(0.75)
    finally:
        watcher.stop()


def test_118_preview_client_watcher_signature_is_order_independent() -> None:
    alpha = SimpleNamespace(hwnd=100, pid=10, title="EVE - Alpha", character="Alpha")
    bravo = SimpleNamespace(hwnd=200, pid=20, title="EVE - Bravo", character="Bravo")
    assert PreviewClientWatcher._client_signature([alpha, bravo]) == PreviewClientWatcher._client_signature([bravo, alpha])


def _ore(type_id: int, name: str, output: int) -> ReprocessingSource:
    return ReprocessingSource(
        type_id=type_id,
        name=name,
        group_name="Veldspar",
        category_name="Asteroid",
        market_path="Asteroid / Veldspar",
        portion_size=1,
        volume=0.1,
        outputs=((34, output),),
    )


def test_118_mining_family_stock_combines_raw_compressed_and_grade_variants() -> None:
    sources = [
        _ore(1, "Veldspar", 1),
        _ore(2, "Compressed Veldspar", 1),
        _ore(3, "Dense Veldspar", 1),
        _ore(4, "Compressed Dense Veldspar", 1),
    ]
    plan = build_mining_plan(
        {34: 10_000},
        sources,
        {1: 2_000, 2: 2_000, 3: 500, 4: 500},
        lambda _source: 1.0,
        material_kinds={34: "mineral"},
        selected_space="all",
    )
    assert len(plan.rows) == 1
    row = plan.rows[0]
    assert row.name == "Veldspar"
    assert row.owned_units == 5_000
    assert row.used_owned_units == 5_000
    assert row.mine_units == 5_000


def test_118_compressed_gas_keeps_decompression_loss_semantics() -> None:
    assert gas_decompression_efficiency("", 0) == pytest.approx(0.80)
    assert gas_decompression_efficiency("Athanor", 5) == pytest.approx(0.89)
    assert gas_decompression_efficiency("Tatara", 5) == pytest.approx(0.95)
    mining = source("app/industry_mining_widget.py")
    assert "compressed_usable = int(math.floor(compressed_owned * efficiency" in mining
    assert "after_compressed = max(0, after_raw - compressed_usable)" in mining
    assert "to_collect = int(math.ceil(after_compressed / max(0.01, efficiency)" in mining
    assert "owned_units=raw_owned + compressed_usable" in mining


def test_118_mining_storage_locations_are_persistent_per_category_and_stock_first() -> None:
    config = source("app/config.py")
    mining = source("app/industry_mining_widget.py")
    production = source("app/industry_widget.py")
    data = source("app/industry_data.py")
    for kind in ("asteroid", "moon", "ice", "gas"):
        assert f'"industry_mining_storage_locations_{kind}": []' in config
    assert "def inventory_by_location" in production
    assert "def inventory_location_names" in production
    assert "def mining_products" in data
    assert "for profile in self.production.station_profiles():" in mining
    assert "rows.sort(key=lambda row: (0 if row[2] > 0 else 1" in mining
    assert 'item.setBackground(QColor("#173d2a"))' in mining
    assert "self.config.set(self._storage_key(kind)" in mining


def test_118_translation_overlay_has_identical_eight_language_keysets() -> None:
    assert [code for code, _ in LANGUAGE_OPTIONS] == ["pt-BR", "en", "es", "fr", "de", "it", "ru", "zh-CN"]
    keys = set(TRANSLATIONS["en"])
    assert len(keys) == 1590
    for language, _label in LANGUAGE_OPTIONS:
        assert set(TRANSLATIONS[language]) == keys
    for key in (
        "industrial_mining_storage_group",
        "industrial_mining_storage_hint",
        "industrial_mining_storage_detected",
    ):
        assert key in keys
