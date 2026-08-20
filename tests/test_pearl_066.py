from __future__ import annotations

from pathlib import Path

from app.map_live_data import METRIC_KEYS

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_version_and_network_identity_are_066() -> None:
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


def test_live_metric_set_matches_requested_public_layers() -> None:
    assert METRIC_KEYS == (
        "npc_kills",
        "ship_jumps",
        "ship_kills",
        "pod_kills",
        "adm",
        "skyhooks",
    )
    live = source("app/map_live_data.py")
    for route in (
        "/universe/system_kills/",
        "/universe/system_jumps/",
        "/sovereignty/systems/",
        "/skyhooks/raidable/",
    ):
        assert route in live


def test_map_metric_controls_are_icon_only_and_stay_below_map_widget() -> None:
    main = source("app/main_window.py")
    assert 'self.map_attached_layout.addWidget(self.map_tool, 1)' in main
    assert 'self.map_attached_layout.addWidget(self.map_live_controls, 0)' in main
    assert '("npc_kills", "🐀"' in main
    assert '("ship_kills", "💥"' in main
    assert '("pod_kills", "☠"' in main
    assert '("adm", "🛡"' in main
    assert '("skyhooks", "🪝"' in main
    assert 'setRange(25, 250)' in main
    assert 'self.config.set("map_live_metric_scale", value)' in main


def test_white_metric_layer_has_true_off_state_and_zero_values_are_hidden() -> None:
    main = source("app/main_window.py")
    map_widget = source("app/map_tool/widget.py")
    assert 'values = self._live_map_metrics.get(key, {}) if key else {}' in main
    assert 'if metric_value > 0 and metric_maximum > 0:' in map_widget
    assert 'QColor(255, 255, 255, 38)' in map_widget


def test_intel_clear_is_white_and_wormhole_marker_colors_remain_distinct() -> None:
    map_widget = source("app/map_tool/widget.py")
    assert 'color = QColor("#ffffff")' in map_widget
    assert 'color = QColor("#e5383b")' in map_widget
    assert 'edge_color = QColor("#ff9f1c")' in map_widget
    assert 'accent = QColor("#f4d35e") if hub == "Thera" else QColor("#e5383b")' in map_widget
    assert 'QColor("#080808")' in map_widget
    assert 'Qt.PenStyle.CustomDashLine' in map_widget
    assert 'pen.setDashOffset(-(now * speed))' in map_widget


def test_wormhole_alerts_are_region_scoped_and_only_alerted_keys_are_seen() -> None:
    main = source("app/main_window.py")
    assert 'relevant_regions = self._character_regions_for_wormhole_alerts()' in main
    assert 'region in relevant_regions' in main
    assert 'alerted_keys = [str(row.get("key", "") or "") for row in new_relevant]' in main
    assert 'wormhole_alert_sound_preset", "siren"' in main
    assert '"state": "wormhole"' in main
    assert '"channel": "EVE-Scout"' in main


def test_wormhole_parser_and_map_do_not_add_quadratic_scans() -> None:
    map_widget = source("app/map_tool/widget.py")
    assert 'metric_maximum = 0.0' in map_widget
    assert 'wormholes_by_system: dict[str, dict[str, list[dict[str, object]]]] = {}' in map_widget
    assert 'by_hub = wormholes_by_system.get(name, {})' in map_widget


def test_splash_uses_direct_smt_credit_and_is_skipped_for_minimized_start() -> None:
    splash = source("app/splash.py")
    main = source("main.py")
    assert 'https://github.com/Slazanger/SMT' in splash
    assert 'credit_html' in splash
    assert 'splash_credit' in main
    assert 'google.com/url' not in splash.casefold()
    assert 'if not args.minimized:' in main
    assert 'splash = PearlSplash(splash_credit)' in main
    assert 'runtime_marker("splash_show")' in main


def test_new_runtime_strings_are_registered_and_wormhole_filter_is_translated() -> None:
    translations = source("app/translations.py")
    assert '_PEARL_066_TRANSLATIONS' in translations
    assert '"intel_filter_wormhole"' in translations
    assert '"wormhole_chat_message"' in translations
    assert '"map_metric_jumps_tooltip_button"' in translations
