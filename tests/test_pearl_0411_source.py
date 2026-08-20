from pathlib import Path
import wave

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_0411() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_route_actions_are_split_for_narrow_panels() -> None:
    main = source("app/main_window.py")
    for name in (
        "navigation_calculate_button",
        "navigation_set_destination_button",
        "navigation_clear_current_button",
    ):
        section = main[main.index(f"self._set_compact_long_button(\n            self.{name}") :]
        assert "maximum_line=8" in section[:300]
        assert "split=False" in section[:300]


def test_fart_and_police_siren_are_bundled_pcm_presets() -> None:
    alerts = source("app/alerts.py")
    assert '"siren"' in alerts and '"fart"' in alerts and '"custom"' in alerts
    assert 'resource_path("resources", "fart_alert.wav")' in alerts
    for filename in ("fart_alert.wav", "siren_alert.wav"):
        path = ROOT / "resources" / filename
        assert path.exists() and path.stat().st_size > 1000
        with wave.open(str(path), "rb") as audio:
            assert audio.getnchannels() == 1
            assert audio.getsampwidth() == 2
            assert audio.getframerate() == 44100
            assert audio.getnframes() > 1000


def test_preview_show_hide_hotkey_is_next_to_toolbar_actions() -> None:
    preview = source("app/preview_tool.py")
    assert preview.count("self.toggle_previews_hotkey = HotkeyCaptureEdit()") == 1
    toolbar_section = preview[preview.index("self.show_all_button = self._t_button") : preview.index("self.client_table = QTableWidget")]
    assert "self.hide_all_button" in toolbar_section
    assert "self.toggle_previews_hotkey" in toolbar_section
    assert '"toggle_previews_hotkey": normalize_hotkey' in preview


def test_pharolux_near_cyno_waypoints_is_cached_and_animated() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    config = source("app/config.py")
    assert '"pharolux_cache": {}' in config
    assert '"pharolux_nearby_gate_limit": 2' in config
    assert "def _route_cyno_waypoints" in main
    assert "def _pharolux_route_suggestions" in main
    assert '"pharolux_suggestions": self._pharolux_route_suggestions()' in main
    assert "self._animated_pharolux_markers" in widget
    assert 'QColor("#28d7ff")' in widget
    assert 'QColor("#8eeeff")' in widget
    assert '"map_pharolux_tooltip"' in widget


def test_expanded_danger_regions_have_cluster_spacing() -> None:
    widget = source("app/map_tool/widget.py")
    assert "def _separate_danger_region_clusters" in widget
    assert "Move each external region as one rigid" in widget
    assert "overlaps_main" in widget
    assert "overlaps_cluster" in widget
    assert "self._separate_danger_region_clusters(region, layouts, positions, danger)" in widget
