from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_map_refresh_is_full_refresh_and_label_is_short() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    translations = source("app/translations.py")
    assert "refreshAllRequested = Signal()" in widget
    assert "self.refresh_button.clicked.connect(self._request_full_refresh)" in widget
    assert "self.map_tool.refreshAllRequested.connect(self.refresh_all_map_data)" in main
    assert "def refresh_all_map_data" in main
    assert "self.refresh_esi_locations(automatic=False)" in main
    assert "self.auto_discover_ansiblex_esi(force=True)" in main
    assert "self.refresh_cached_pharolux_background(force=True)" in main
    assert '"map_refresh": "Atualizar"' in translations
    assert "self.location_refresh_timer.setInterval(10_000)" in main
    assert "self.location_ui_buffer_timer.setInterval(220)" in main


def test_esi_reconnect_preserves_cached_application_state() -> None:
    main = source("app/main_window.py")
    assert "merged_record = dict(existing)" in main
    assert "merged_record.update(record)" in main
    assert "record = merged_record" in main
    assert "refresh_cached_pharolux_background(force=True)" in main


def test_pharolux_global_cache_keeps_character_access_permissions() -> None:
    main = source("app/main_window.py")
    assert 'cached_row["character_ids"] = sorted(access_ids)' in main
    assert "def _cached_global_pharolux_rows" in main
    assert "if int(character_id) in access_ids" in main
    assert "return self._cached_global_pharolux_rows(character_id)" in main


def test_release_version_is_056() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
