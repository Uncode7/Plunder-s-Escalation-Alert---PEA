from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_062() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    assert "user_agent(" in source("app/universe.py")
    assert "user_agent(" in source("app/killfeed.py")


def test_audio_no_longer_loads_qtmultimedia_or_ffmpeg() -> None:
    alerts = source("app/alerts.py")
    spec = source("PEARL.spec")
    assert "from PySide6.QtMultimedia" not in alerts
    assert "winsound.PlaySound" in alerts
    assert 'SUPPORTED_AUDIO_EXTENSIONS = {".wav"}' in alerts
    assert 'runtime_marker(' in alerts
    assert "QtMultimedia" not in spec
    assert "collect_all" not in spec


def test_detached_map_zoom_option_has_visible_context() -> None:
    main = source("app/main_window.py")
    assert 'self.map_follow_zoom_checkbox.setText(self.tr("map_follow_force_zoom"))' in main


def test_obsolete_pea_artwork_is_not_bundled() -> None:
    assert not (ROOT / "resources" / "pea.ico").exists()
    assert not (ROOT / "resources" / "pea.png").exists()
    assert (ROOT / "resources" / "pearl.ico").exists()


def test_crash_diagnostics_remain_enabled() -> None:
    assert (ROOT / "app" / "crash_diagnostics.py").exists()
    main = source("main.py")
    assert "install_crash_diagnostics" in main
