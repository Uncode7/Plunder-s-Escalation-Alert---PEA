import json
from pathlib import Path

from app.config import ConfigStore
from app.esi_settings import DEFAULT_ESI_CLIENT_ID, DEFAULT_REDIRECT_URI


def test_migrates_legacy_single_channel(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps({
            "selected_channel": "imperium expedictions",
            "sound_path": "C:/sounds/custom.wav",
        }),
        encoding="utf-8",
    )
    config = ConfigStore(path)
    profile = config.get("channel_profiles")["imperium expedictions"]
    assert profile["enabled"] is True
    assert profile["sound_preset"] == "custom"
    assert profile["custom_sound_path"] == "C:/sounds/custom.wav"


def test_keeps_multiple_channel_profiles(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    profiles = {
        "imperium expedictions": {
            "enabled": True,
            "sound_preset": "money",
            "custom_sound_path": "",
        },
        "isk.imperium": {
            "enabled": True,
            "sound_preset": "siren",
            "custom_sound_path": "",
        },
    }
    path.write_text(json.dumps({"channel_profiles": profiles}), encoding="utf-8")
    config = ConfigStore(path)
    assert config.get("channel_profiles") == profiles


def test_migrates_old_default_keywords(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"required_keywords": ["10/10", "10-10"]}), encoding="utf-8")
    config = ConfigStore(path)
    assert config.get("required_keywords") == ["10/10", "10-10", "10.10", "10 10", "1010"]


def test_preserves_custom_keywords(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"required_keywords": ["10/10", "selling"]}), encoding="utf-8")
    config = ConfigStore(path)
    assert config.get("required_keywords") == ["10/10", "selling"]


def test_my_escalations_defaults(tmp_path: Path) -> None:
    config = ConfigStore(tmp_path / "config.json")
    assert config.get("default_purchase_price_millions") == 150.0
    assert config.get("my_escalations") == []
    assert config.get("faction_filters")["angel"]["enabled"] is True
    assert "acns" in config.get("faction_filters")["angel"]["aliases"]
    assert config.get("selected_faction") == "angel"
    assert config.get("allow_unknown_faction") is True
    assert config.get("esi_characters") == []
    assert config.get("mail_sync_sender_character_id") is None
    assert config.get("mail_sync_receiver_character_id") is None
    assert config.get("navigation_origin") == "manual"
    assert config.get("navigation_jdc_level") == 5
    assert config.get("navigation_black_ops_ship") == "Redeemer"
    assert config.get("navigation_jump_fuel_conservation_level") == 5
    assert config.get("navigation_conduit_passengers") == 0
    assert config.get("navigation_use_conduit") is False
    assert config.get("navigation_isotope_prices")["17889"] == 850.0
    assert config.get("preview_crop_favorites") == {}
    assert config.get("preview_custom_windows") == []
    assert config.get("preview_profile_schema_version") == 0
    assert config.get("preview_keep_pea_on_top") is True
    assert config.get("esi_client_id") == DEFAULT_ESI_CLIENT_ID
    assert config.get("esi_redirect_uri") == DEFAULT_REDIRECT_URI


def test_migrates_blank_esi_registration_to_embedded_app(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps({"esi_client_id": "", "esi_redirect_uri": ""}),
        encoding="utf-8",
    )
    config = ConfigStore(path)
    assert config.get("esi_client_id") == DEFAULT_ESI_CLIENT_ID
    assert config.get("esi_redirect_uri") == DEFAULT_REDIRECT_URI


def test_custom_config_path_does_not_import_legacy_file(tmp_path, monkeypatch):
    import app.config as config_module

    legacy = tmp_path / "legacy.json"
    legacy.write_text('{"language":"pt-BR","my_escalations":[{"id":"legacy"}]}', encoding="utf-8")
    monkeypatch.setattr(config_module, "legacy_config_path", lambda: legacy)
    custom = tmp_path / "custom" / "config.json"
    store = config_module.ConfigStore(custom)
    assert store.get("my_escalations") == []
    assert not custom.exists()


def test_default_config_imports_a_copy_of_legacy_file(tmp_path, monkeypatch):
    import app.config as config_module

    legacy = tmp_path / "legacy.json"
    legacy.write_text('{"language":"pt-BR","my_escalations":[{"id":"legacy"}]}', encoding="utf-8")
    target = tmp_path / "pearl" / "config.json"
    monkeypatch.setattr(config_module, "legacy_config_path", lambda: legacy)
    monkeypatch.setattr(config_module, "config_path", lambda: target)
    store = config_module.ConfigStore()
    assert store.get("my_escalations") == [{"id": "legacy"}]
    assert target.exists()
    assert legacy.read_text(encoding="utf-8").startswith('{"language"')
