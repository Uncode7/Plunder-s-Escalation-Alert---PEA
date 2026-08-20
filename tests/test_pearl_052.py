from __future__ import annotations

from pathlib import Path

from app.ansiblex import AnsiblexLink
from app.config import ConfigStore
from app.navigation import HybridStep, pharolux_support_options, plan_cyno_support_route

ROOT = Path(__file__).resolve().parents[1]
LY = 9_460_000_000_000_000.0


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_052() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_escalation_alarm_controls_live_in_manual_settings_dialog() -> None:
    main = source("app/main_window.py")
    assert "manual_settings_root.addWidget(self.escalation_alarm_group)" in main
    assert "layout.addWidget(self.escalation_alarm_group)" not in main


def test_intel_filters_default_and_persist_automatically(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    config = ConfigStore(path)
    assert config.get("intel_channel_patterns") == ["int", "intel"]
    config.set("intel_channel_patterns", ["east", "imperium"])
    assert ConfigStore(path).get("intel_channel_patterns") == ["east", "imperium"]
    main = source("app/main_window.py")
    assert 'self.config.set("intel_channel_patterns", values)' in main


def test_map_route_clear_invalidates_worker_and_drops_animated_items() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert "def _invalidate_pending_navigation_result" in main
    assert "self._navigation_generation += 1" in main
    assert "self.map_tool.clear_route_visuals()" in main
    assert "def clear_route_visuals" in widget
    assert "self._animated_route_items.clear()" in widget


def test_route_animation_runs_with_precise_60fps_timer() -> None:
    widget = source("app/map_tool/widget.py")
    assert "self.animation_timer.setTimerType(Qt.TimerType.PreciseTimer)" in widget
    assert "self.animation_timer.setInterval(33)" in widget
    assert "pen.setDashOffset(dash_offset)" in widget


def test_all_discovered_pharolux_layer_uses_filled_pink_markers() -> None:
    widget = source("app/map_tool/widget.py")
    translations = source("app/translations.py")
    assert "self.show_all_pharolux = QCheckBox()" in widget
    assert '"all_pharolux": self.show_all_pharolux.isChecked()' in widget
    assert 'pink_fill = QColor("#ff4fa3")' in widget
    assert "QBrush(pink_fill)" in widget
    assert '"map_layer_all_pharolux"' in translations


def test_pharolux_cache_is_merged_and_consumed_from_route_worker() -> None:
    main = source("app/main_window.py")
    assert "merged_character_rows" in main
    assert "def _consume_embedded_pharolux_cache" in main
    assert 'clean.pop("_pharolux_cache_refresh", {})' in main
    assert main.count('"_pharolux_cache_refresh": pharolux_cache_refresh') >= 3
    assert "active_pharolux_beacons" in main


def test_find_pharolux_sends_structure_then_ansiblex_tail() -> None:
    main = source("app/main_window.py")
    assert "route_systems = item.get(\"cyno_route\", [])" in main
    assert "self.esi_client.set_destinations(" in main
    assert "staging_steps + 1 + tail_steps" in main
    assert "pharolux_support_options(" in main


def _details() -> dict[str, dict[str, object]]:
    names = ["A", "B", "C", "D", "X", "Y", "Z"]
    return {
        name: {
            "id": 30_000_001 + index,
            "security": -0.1,
            "region": "Test",
            "position": [index * 0.15 * LY, 0.0, 0.0],
        }
        for index, name in enumerate(names)
    }


def test_pharolux_near_ansiblex_is_selected_when_it_shortens_cyno_route() -> None:
    stargates = {
        "A": ["X"],
        "X": ["A", "Y"],
        "Y": ["X", "Z"],
        "Z": ["Y", "D"],
        "D": ["Z", "C"],
        "C": ["D"],
        "B": [],
    }
    links = [AnsiblexLink("bc", "B", "C")]
    jump_steps = [HybridStep("A", "D", "jump", 0.45)]
    beacons = [{
        "structure_id": 99,
        "system_id": 30_000_002,
        "system": "B",
        "name": "Route Beacon",
    }]

    options = pharolux_support_options(
        _details(), stargates, links, jump_steps, beacons,
        maximum_range_ly=8.0,
        character_id=7,
        use_ansiblex=True,
        nearby_step_limit=2,
    )
    assert options
    assert options[0]["ansiblex_count"] == 1
    assert options[0]["cyno_route"] == ["B", "C", "D"]

    route = plan_cyno_support_route(
        stargates,
        links,
        "A",
        jump_steps,
        character_id=7,
        use_ansiblex=True,
        system_details=_details(),
        pharolux_beacons=beacons,
        maximum_range_ly=8.0,
        use_pharolux=True,
        allow_pharolux_bridge=True,
        nearby_step_limit=2,
    )
    assert route.available
    assert route.bridge_count == 1
    assert route.ansiblex_count == 1
    assert route.systems == ("A", "B", "C", "D")
    assert route.segments[0].role == "pharolux_bridge_then_travel"
