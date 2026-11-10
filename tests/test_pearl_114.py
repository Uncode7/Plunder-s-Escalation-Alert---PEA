from __future__ import annotations

from pathlib import Path

from app.config import ConfigStore


ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_release_identity_is_114() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    assert "PEARL 1.1.10" in source("build_exe.bat")


def test_item_view_palette_is_explicit_for_windows_10_and_11() -> None:
    theme = source("app/ui_theme.py")
    main = source("main.py")
    assert "QAbstractItemView" in theme
    assert "alternate-background-color: #111b16" in theme
    assert "selection-background-color: #76551b" in theme
    assert "selection-color: #fff4d1" in theme
    assert "QListWidget::item:selected" in theme
    assert "QTreeWidget::item:selected" in theme
    assert "QTableWidget::item:selected" in theme
    assert "app.setStyleSheet(application_stylesheet())" in main


def test_map_opacity_is_saved_in_immediate_and_bulk_paths() -> None:
    main = source("app/main_window.py")
    assert 'self.map_opacity_slider.setValue(self._saved_detached_map_background_opacity())' in main
    assert '"detached_map_background_opacity": (' in main
    assert 'self.config.set("detached_map_background_opacity", opacity)' in main
    assert 'get("detached_map_background_opacity", 82) or 82' not in main


def test_map_opacity_round_trips_in_config_including_zero(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    store = ConfigStore(path)
    store.set("detached_map_background_opacity", 37)
    assert ConfigStore(path).get("detached_map_background_opacity") == 37

    reloaded = ConfigStore(path)
    reloaded.set("detached_map_background_opacity", 0)
    assert ConfigStore(path).get("detached_map_background_opacity") == 0
