from __future__ import annotations

from pathlib import Path

from app.pathfinder import (
    decode_browser_snapshot,
    endpoint_rows_for_system,
    is_wormhole_system,
    normalize_pathfinder_connections,
)

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def sample_snapshot() -> dict[str, object]:
    return {
        "status": "ready",
        "characterId": 2110000001,
        "location": {"id": 31000001, "name": "J100001"},
        "maps": [{
            "config": {"id": 7, "name": "Home Chain"},
            "data": {
                "systems": [
                    {"id": 101, "systemId": 30001234, "name": "1DQ1-A", "region": {"name": "Delve"}},
                    {"id": 102, "systemId": 31000001, "name": "J100001", "region": {"name": "A-R00001"}},
                    {"id": 103, "systemId": 30001235, "name": "T5ZI-S", "region": {"name": "Delve"}},
                ],
                "connections": [
                    {"id": 501, "source": 101, "target": 102, "scope": "wh", "type": ["wh_fresh"]},
                    {"id": 502, "source": 101, "target": 103, "scope": "stargate", "type": []},
                ],
            },
        }],
    }


def test_release_identity_is_070() -> None:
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


def test_pathfinder_snapshot_normalizes_only_wormholes() -> None:
    rows = normalize_pathfinder_connections(sample_snapshot())
    assert len(rows) == 1
    assert rows[0]["map_name"] == "Home Chain"
    assert rows[0]["source"] == "1DQ1-A"
    assert rows[0]["target"] == "J100001"
    assert rows[0]["types"] == ["wh_fresh"]
    assert endpoint_rows_for_system("1dq1-a", rows)[0]["destination"] == "J100001"


def test_pathfinder_snapshot_decoder_is_safe() -> None:
    assert decode_browser_snapshot("not json") == {}
    assert decode_browser_snapshot('{"status":"ready"}') == {"status": "ready"}


def test_wormhole_space_detection_covers_jspace_and_special_hubs() -> None:
    assert is_wormhole_system("J100001")
    assert is_wormhole_system("thera")
    assert is_wormhole_system("Barbican")
    assert not is_wormhole_system("1DQ1-A")


def test_pathfinder_remains_top_level_after_teamwork_moves_into_planner() -> None:
    main = source("app/main_window.py")
    block = main[main.index("self.teamwork_tool = TeamworkFCWidget"):main.index("self.tabs.currentChanged.connect")]
    assert 'self.planner_tabs.insertTab(2, self.teamwork_tool, "")' in block
    assert "self.pathfinder_tool = PathfinderWidget" in block
    assert 'self.tabs.addTab(self.pathfinder_tool, "")' in block
    assert 'self.tabs.addTab(self.teamwork_tool, "")' not in block
    assert "self.pathfinder_tab_index = 5" in main

def test_pathfinder_browser_bridge_reads_live_frontend_state() -> None:
    widget = source("app/pathfinder_widget.py")
    assert "QtWebView2Widget" in widget
    assert "getCurrentMapData" in widget
    assert "getCurrentCharacterId" in widget
    assert "getCurrentLocationData" in widget
    assert "evaluate_js" in widget
    assert "create_companion_view" in widget
    assert "is_pathfinder_map_url" in widget
    assert "PySide6.QtWebView" not in widget
    assert "runJavaScript" not in widget


def test_pathfinder_overlay_and_detached_switch_are_integrated() -> None:
    main = source("app/main_window.py")
    map_widget = source("app/map_tool/widget.py")
    detached = source("app/detached_map.py")
    assert "normalize_pathfinder_connections" in main
    assert "set_pathfinder_connections" in main
    assert "_pathfinder_should_own_detached_map" in main
    assert 'window.show_surface("pathfinder")' in main
    assert 'window.show_surface("map")' in main
    assert "self._pathfinder_connections" in map_widget
    assert 'QColor("#35d7ff")' in map_widget
    assert 'self.text("pathfinder_map_label"' in map_widget
    assert "QStackedLayout" in detached
    assert "set_pathfinder_widget" in detached


def test_build_environment_checks_native_webview_before_startup() -> None:
    checker = source("tools/check_build_environment.py")
    spec = source("PEARL.spec")
    assert 'QTWEBVIEW2_VERSION = "0.5.0"' in checker
    assert 'PYTHONNET_VERSION = "3.1.0"' in checker
    assert '"qtwebview2"' in checker
    assert '"pythonnet"' in checker
    assert '"PySide6.QtWebEngineCore"' not in checker
    assert "importlib.import_module(module_name)" in checker
    assert "'qtwebview2'" in spec and "'pythonnet'" in spec
    assert "'wryview'" not in spec
    assert "'PySide6.QtWebEngineCore'" in spec
    assert "'PySide6.QtWebEngineWidgets'" in spec
    assert "PySide6-Addons>=6.11,<7" in source("requirements.txt")
    assert "check_qt_symbol_imports.py" in source("install_requirements.bat")
    assert "check_qt_symbol_imports.py" in source("build_exe.bat")
    qt_audit = source("tools/check_qt_symbol_imports.py")
    assert "Qt names sem import/definicao" in qt_audit

def test_pathfinder_feature_is_optional_and_persisted() -> None:
    config = source("app/config.py")
    widget = source("app/pathfinder_widget.py")
    assert '"pathfinder_integration_enabled": True' in config
    assert '"pathfinder_auto_detached_map": True' in config
    assert '"pathfinder_connections_cache": []' in config
    assert "except (ImportError, RuntimeError)" in widget
    assert "def _webview_type" in widget
    assert "probe_webview_backend" in widget
    assert "retry_embedded_browser" in widget
    assert "PEARL_PATHFINDER_WEBVIEW_READY" not in widget
