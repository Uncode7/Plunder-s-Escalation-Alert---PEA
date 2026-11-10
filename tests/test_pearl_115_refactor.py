from __future__ import annotations

import json
from pathlib import Path

from app.config import ConfigStore
from app.runtime_profile import user_agent
from app.update_manager import UPDATE_USER_AGENT

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_runtime_profile_is_production_pearl() -> None:
    profile = source("app/runtime_profile.py")
    assert 'PRODUCT_NAME = "PEARL"' in profile
    assert 'DATA_FOLDER = "PlunderPEARL"' in profile
    assert 'SINGLE_INSTANCE_NAME = "PEARL-' in profile
    assert 'PATHFINDER_PROFILE_FOLDER = "PEARL-Pathfinder-WebView2"' in profile
    assert 'EXECUTABLE_BASENAME = "PEARL"' in profile
    assert "PlunderPEARL-Test" not in profile
    assert "IS_EXPERIMENTAL" not in profile


def test_production_paths_have_no_test_bootstrap_contract() -> None:
    paths = source("app/app_paths.py")
    main = source("main.py")
    assert 'APP_NAME = "PEARL"' in paths
    assert 'return user_data_dir() / "pearl.log"' in paths
    assert 'return user_data_dir() / "pearl-crash.log"' in paths
    assert "bootstrap_test_profile_from_stable" not in paths
    assert "sanitize_test_config_payload" not in paths
    assert "stable_config_path" not in paths
    assert "bootstrap_test_profile_from_stable" not in main


def test_production_config_uses_existing_pearl_profile_directly(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    production = tmp_path / "PlunderPEARL"
    production.mkdir()
    payload = {
        "language": "pt-BR",
        "start_with_windows": True,
        "check_updates_automatically": True,
        "sentinel": "production",
    }
    config_path = production / "config.json"
    config_path.write_text(json.dumps(payload), encoding="utf-8")

    store = ConfigStore()
    assert store.get("language") == "pt-BR"
    assert store.get("start_with_windows") is True
    assert store.get("check_updates_automatically") is True
    assert store.get("sentinel") == "production"
    assert json.loads(config_path.read_text(encoding="utf-8"))["sentinel"] == "production"
    assert not (tmp_path / "PlunderPEARL-Test").exists()


def test_legacy_pea_config_migrates_only_when_production_config_is_missing(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    legacy = tmp_path / "PlunderEscalationAlert"
    legacy.mkdir()
    (legacy / "config.json").write_text(
        json.dumps({"language": "es", "sentinel": "legacy"}), encoding="utf-8"
    )

    store = ConfigStore()
    assert store.get("language") == "es"
    assert store.get("sentinel") == "legacy"
    production_path = tmp_path / "PlunderPEARL" / "config.json"
    assert production_path.is_file()
    assert json.loads(production_path.read_text(encoding="utf-8"))["sentinel"] == "legacy"


def test_config_recovers_last_valid_backup(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    store = ConfigStore(path)
    store.set("language", "pt-BR")
    store.set("language", "en")
    backup = path.with_suffix(".bak")
    assert json.loads(backup.read_text(encoding="utf-8"))["language"] == "pt-BR"

    path.write_text("{broken", encoding="utf-8")
    recovered = ConfigStore(path)
    assert recovered.get("language") == "pt-BR"
    assert json.loads(path.read_text(encoding="utf-8"))["language"] == "pt-BR"


def test_config_suppresses_redundant_serialization_writes() -> None:
    config = source("app/config.py")
    assert 'if payload == self._last_saved_payload and self.path.exists():' in config
    assert 'self._last_saved_payload = payload' in config


def test_chatlog_discovery_is_combined_and_off_gui_thread() -> None:
    chatlogs = source("app/chatlogs.py")
    main = source("app/main_window.py")
    assert "def discover_channels_and_characters(" in chatlogs
    assert "files = _recent_chatlog_files(chatlogs_dir, max_files)" in chatlogs
    assert 'self.background_tasks.start(' in main
    assert '"chatlog_discovery"' in main
    assert "discover_channels_and_characters" in main


def test_shared_ui_policies_are_single_source_of_truth() -> None:
    widgets = source("app/ui_widgets.py")
    theme = source("app/ui_theme.py")
    assert "class NoWheelComboBox(QComboBox):" in widgets
    assert "class NoWheelSpinBox(QSpinBox):" in widgets
    assert "class NoWheelDoubleSpinBox(QDoubleSpinBox):" in widgets
    assert "class CompactStatusLabel(QLabel):" in widgets
    assert "def application_stylesheet()" in theme
    for module in (
        "app/teamwork_widget.py",
        "app/industry_widget.py",
        "app/timers.py",
        "app/map_tool/widget.py",
    ):
        assert "ui_widgets import" in source(module)


def test_network_identity_is_centralized_and_versioned() -> None:
    assert user_agent("universe") == "PEARL/1.1.10 (universe)"
    for module in (
        "app/universe.py",
        "app/killfeed.py",
        "app/map_live_data.py",
        "app/industry_data.py",
        "app/industry_market.py",
    ):
        text = source(module)
        assert "user_agent(" in text
        assert "/1.1.6" not in text


def test_startup_has_no_artificial_three_second_splash_delay() -> None:
    main = source("main.py")
    assert "QTimer.singleShot(0, reveal_main_window)" in main
    assert "3000 - elapsed_ms" not in main


def test_build_browser_and_autostart_use_production_names() -> None:
    assert 'name="PEARL"' in source("PEARL.spec")
    assert r"dist\PEARL.exe" in source("build_exe.bat")
    assert 'APP_RUN_NAME = "PEARL_PlunderEscalationRoutesLocals"' in source("app/autostart.py")
    helper = source("app/pathfinder_webview.py")
    assert "BROWSER_PROFILE_FOLDER = PATHFINDER_PROFILE_FOLDER" in helper
    assert 'PATHFINDER_PROFILE_FOLDER = "PEARL-Pathfinder-WebView2"' in source("app/runtime_profile.py")


def test_experimental_badge_and_runtime_ui_are_removed() -> None:
    main = source("app/main_window.py")
    theme = source("app/ui_theme.py")
    translations = source("app/translations_111.py")
    assert "test_badge_label" not in main
    assert "testBadge" not in theme
    assert "test_build_badge" not in translations


def test_project_map_and_refactor_changelog_are_release_gates() -> None:
    assert (ROOT / "PROJECT_MAP.md").is_file()
    assert (ROOT / "CHANGELOG_REFACTOR.md").is_file()


def test_clean_production_profile_enables_update_checks_by_default(tmp_path: Path) -> None:
    store = ConfigStore(tmp_path / "config.json")
    assert store.get("check_updates_automatically") is True


def test_updater_uses_production_runtime_identity() -> None:
    assert UPDATE_USER_AGENT == "PEARL/1.1.10 (updater)"
