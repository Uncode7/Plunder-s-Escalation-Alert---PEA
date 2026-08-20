from __future__ import annotations

from pathlib import Path

from app.map_live_data import METRIC_KEYS, normalize_sovereignty, normalize_sovereignty_structures
from app.navigation import plan_gate_route_with_ansiblex

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_version_and_network_identity_are_067() -> None:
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


def test_sovereignty_is_a_layer_not_a_white_metric() -> None:
    assert "sovereignty" not in METRIC_KEYS
    assert "adm" in METRIC_KEYS
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert '("sovereignty", "🏳"' not in main
    assert "self.show_sovereignty = QCheckBox()" in widget
    assert 'self.show_sovereignty.setText(self.text("map_layer_sovereignty"))' in widget
    assert "_apply_sovereignty_map_layer" in main
    assert "_blue_affiliations()" in main


def test_adm_sources_and_calibration_are_present() -> None:
    live = source("app/map_live_data.py")
    widget = source("app/map_tool/widget.py")
    assert "/sovereignty/systems/" in live
    assert "/sovereignty/structures/" in live
    assert "vulnerability_occupancy_level" in live
    assert 'f"ADM {adm_value:.1f} · "' in widget
    assert '"adm_font"' in widget
    assert '"adm_label_x"' in widget
    assert '"adm_label_y"' in widget


def test_sovereignty_normalizers_keep_owner_and_adm() -> None:
    names = {30000001: "AAA"}
    sov, owners = normalize_sovereignty(
        [{"system_id": 30000001, "alliance_id": 99, "military_index": 4.0}], names
    )
    assert owners == {99}
    assert sov["AAA"]["owner_id"] == 99
    adm = normalize_sovereignty_structures(
        [{"solar_system_id": 30000001, "vulnerability_occupancy_level": 5.25}], names
    )
    assert adm["AAA"] == 5.25


def test_universe_is_a_separate_icon_and_wormholes_mark_regions() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'self.universe_button.setText("🌌")' in widget
    assert "toolbar.addWidget(self.universe_button)" in widget
    assert 'self.region_combo.addItem(self.text("map_universe")' not in widget
    assert "wormhole_regions" in widget
    assert '"wormhole_universe_tooltip"' in widget
    assert "blink = (math.sin" in widget


def test_first_start_splash_has_three_second_minimum_but_tray_activation_does_not() -> None:
    main = source("main.py")
    assert "remaining_ms = max(0, 3000 - elapsed_ms)" in main
    activation = main.split("def activate_primary_instance() -> None:", 1)[1].split("if not args.minimized:", 1)[0]
    assert "window.show_normal()" in activation
    assert "PearlSplash" not in activation


def test_favorites_are_opened_from_map_control_bar() -> None:
    main = source("app/main_window.py")
    assert "self.map_favorites_button = QPushButton(panel)" in main
    assert 'self.map_favorites_button.setText(self.tr("map_favorites_button"))' in main
    assert "self.show_navigation_favorites_dialog" in main
    assert "self.navigation_favorites_toggle_button.setVisible(False)" in main
    assert "layout.addWidget(self.map_live_status_label)" not in main


def test_gate_route_can_optionally_use_thera_connections() -> None:
    stargates = {
        "A": ["B"],
        "B": ["A", "C"],
        "C": ["B", "D"],
        "D": ["C"],
    }
    wormholes = [
        {"system": "A", "hub": "Thera", "status": "active"},
        {"system": "D", "hub": "Thera", "status": "active"},
    ]
    normal = plan_gate_route_with_ansiblex(stargates, (), "A", "D", None, False)
    shortcut = plan_gate_route_with_ansiblex(
        stargates,
        (),
        "A",
        "D",
        None,
        False,
        wormhole_connections=wormholes,
        use_wormholes=True,
    )
    assert normal is not None and normal.total_steps == 3 and normal.wormhole_count == 0
    assert shortcut is not None and shortcut.total_steps == 2
    assert shortcut.systems == ("A", "THERA", "D")
    assert shortcut.wormhole_count == 2
    assert all(step.kind == "wormhole" for step in shortcut.steps)


def test_wormhole_routes_are_not_sent_as_esi_waypoints() -> None:
    main = source("app/main_window.py")
    assert 'route_uses_wormholes = bool((self.temporary_route_result or {}).get("uses_wormholes", False))' in main
    assert "and not route_uses_wormholes" in main
    assert 'self.tr("navigation_wormhole_route_manual")' in main


def test_manual_map_refresh_covers_live_metrics_and_wormholes() -> None:
    main = source("app/main_window.py")
    block = main[main.index("def refresh_all_map_data"):main.index("def _build_map_live_controls")]
    assert "refresh_live_map_data(force=True)" in block
    assert "refresh_wormhole_connections(force=True)" in block
