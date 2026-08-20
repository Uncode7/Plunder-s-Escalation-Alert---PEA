from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_1011_version_identity_and_test_baseline() -> None:
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
    assert "PEARL 1.1.0 connected-change contract" in source("PEARL_NOTES.md")


def test_1011_map_icon_assets_are_packaged_resources() -> None:
    for name in ("incursion_skull.png", "storm_lightning.png", "wormhole_alert.png"):
        path = ROOT / "resources" / "map_icons" / name
        assert path.is_file(), name
        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    spec = source("PEARL.spec")
    assert "('resources', 'resources')" in spec


def test_1011_incursion_uses_hostile_skull_not_cloud() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'point, "incursion_skull", tooltip' in widget
    assert 'fallback_symbol="☠"' in widget
    assert "def _draw_incursion_badge(" in widget
    assert "_draw_cloud_badge" not in widget
    assert "self.show_incursions" in widget
    assert "self._incursion_tooltip" in widget


def test_1011_storm_uses_lightning_cloud_and_preserves_semantics() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'point, "storm_lightning", tooltip' in widget
    assert 'fallback_symbol="🌩"' in widget
    assert "self._storm_color" in widget
    assert 'Qt.PenStyle.SolidLine if strength == "strong" else Qt.PenStyle.DashLine' in widget
    assert "self.show_storms" in widget
    assert "METALIMINAL_STORM_EFFECTS" in widget


def test_1011_thera_turnur_alert_emblem_is_connected_to_existing_rings() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'point, "wormhole_alert", tooltip' in widget
    assert 'fallback_symbol="⚠"' in widget
    assert 'QColor("#f4d35e") if hub == "Thera" else QColor("#e5383b")' in widget
    assert widget.count("self._draw_wormhole_alert_badge(") >= 2  # universe + regional
    assert "self._draw_wormhole_ring(point, ring_radius, hub, tooltip, ring_z)" in widget


def test_1011_map_help_documents_new_connected_symbols() -> None:
    translations = source("app/translations_1011.py")
    for language in ("en", "pt-BR", "es", "fr", "de", "it", "ru", "zh-CN"):
        assert f'"{language}":' in translations
    assert "☠" in translations
    assert "🌩" in translations
    assert "⚠" in translations
    assert "Thera" in translations and "Turnur" in translations
    assert "Strong/Core" in translations or "Forte/Núcleo" in translations
    widget = source("app/map_tool/widget.py")
    assert 'self.text("map_overlay_help_tooltip")' in widget
    assert 'self.text("map_tactical_adjustments_tip")' in widget


def test_1011_detached_map_gets_scene_symbols_but_not_help_control() -> None:
    widget = source("app/map_tool/widget.py")
    assert "self.view" in widget
    assert "self.map_help_button = QToolButton()" in widget
    main = source("app/main_window.py")
    detach = main[main.index("    def detach_map("):main.index("    def attach_map(")]
    assert "self.map_tool.view" in detach
    assert "map_help_button" not in detach


def test_1011_environment_layers_and_public_data_contract_remain_connected() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'self.show_incursions: "incursions"' in widget
    assert 'self.show_storms: "storms"' in widget
    live = source("app/map_live_data.py")
    assert 'self._get_esi("/incursions/")' in live
    assert "EVE_SCOUT_STORM_TRACK_URL" in live
    scopes = source("app/esi_settings.py")
    assert "incursion" not in scopes.casefold()
    assert "storm" not in scopes.casefold()
