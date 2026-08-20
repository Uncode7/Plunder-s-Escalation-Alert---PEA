from __future__ import annotations

from pathlib import Path

from app.preview_sharing import (
    build_crop_favorite,
    build_layout_template,
    crop_values_for_targets,
    layout_values_for_targets,
    shared_hotkey_targets,
)
from app.translations import LANGUAGE_OPTIONS, TRANSLATIONS

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_is_083_for_runtime_build_and_network_identity() -> None:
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


def test_direct_hotkey_is_really_shared_and_offline_profiles_do_not_participate() -> None:
    profiles = {
        "Plunder Skol": {"hotkey": "NumPad1"},
        "PI One": {"hotkey": "NumPad1"},
        "PI Two": {"hotkey": "NumPad1"},
        "Offline PI": {"hotkey": "NumPad1"},
        "Other": {"hotkey": "NumPad2"},
    }
    assert shared_hotkey_targets(
        profiles,
        ["Plunder Skol", "PI One", "PI Two", "Other"],
        "NumPad1",
    ) == ["Plunder Skol", "PI One", "PI Two"]


def test_single_crop_becomes_universal_template_for_any_other_group() -> None:
    favorite = build_crop_favorite(
        {"Plunder Skol": {"crop": {"x": .1, "y": .2, "w": .3, "h": .4}, "zoom": 1.5}},
        ["Plunder Skol"],
    )
    values = crop_values_for_targets(favorite, ["PI One", "PI Two", "PI Three"])
    assert list(values) == ["PI One", "PI Two", "PI Three"]
    assert all(item["crop"] == {"x": .1, "y": .2, "w": .3, "h": .4} for item in values.values())
    assert all(item["zoom"] == 1.5 for item in values.values())


def test_multi_crop_set_can_move_to_completely_different_group_by_slot() -> None:
    favorite = build_crop_favorite(
        {
            "A": {"crop": {"x": .0, "y": .0, "w": .5, "h": .5}, "zoom": 1.0},
            "B": {"crop": {"x": .5, "y": .5, "w": .5, "h": .5}, "zoom": 2.0},
        },
        ["A", "B"],
    )
    values = crop_values_for_targets(favorite, ["X", "Y"])
    assert values["X"]["crop"]["x"] == 0.0
    assert values["Y"]["crop"]["x"] == 0.5
    assert values["Y"]["zoom"] == 2.0


def test_layout_slots_share_positions_and_crops_without_copying_character_identity() -> None:
    layout = build_layout_template(
        {
            "A": {"x": 10, "y": 20, "crop": {"x": 0.0, "y": 0.0, "w": .5, "h": 1.0}, "display_name": "A name", "cycle_order": 1},
            "B": {"x": 400, "y": 20, "crop": {"x": .5, "y": 0.0, "w": .5, "h": 1.0}, "display_name": "B name", "cycle_order": 2},
        },
        ["A", "B"],
        {"x", "y", "cycle_order"},
        include_crops=True,
        grid_enabled=True,
        grid_size=10,
    )
    values = layout_values_for_targets(layout, ["PI One", "PI Two"])
    assert values["PI One"]["x"] == 10
    assert values["PI Two"]["x"] == 400
    assert values["PI One"]["crop"]["w"] == .5
    assert "display_name" not in values["PI One"]


def test_preview_operational_tables_are_online_only_but_profiles_are_not_deleted() -> None:
    text = source("app/preview_tool.py")
    assert "names = list(self.manager.clients)" in text
    assert "offline_keys = [" in text
    assert "if show_offline:" in text
    assert "Profiles for closed accounts stay untouched in config" in text
    assert 'self.config.data["preview_profiles"] = self.profiles' in text
    assert "PROFILE_SCHEMA_VERSION = 3" in text
    assert '"show_offline_profiles": False' in text
    assert 'preview_show_offline_profiles' in text
    assert "if schema < 2:" in text
    assert "if schema < self.PROFILE_SCHEMA_VERSION:" not in text


def test_direct_hotkeys_take_priority_and_cycle_shared_online_candidates() -> None:
    text = source("app/preview_tool.py")
    handle = text.split("def handle_hotkey", 1)[1].split("def _ordered_candidates", 1)[0]
    assert "candidates = self._direct_hotkey_candidates(value)" in handle
    assert handle.index("candidates = self._direct_hotkey_candidates(value)") < handle.index("cycle_next_hotkey")
    assert 'self._cycle_candidates(candidates, 1, source="hotkey:shared")' in handle


def test_preview_083_copy_exists_in_all_eight_languages() -> None:
    languages = [code for code, _label in LANGUAGE_OPTIONS]
    assert languages == ["pt-BR", "en", "es", "fr", "de", "it", "ru", "zh-CN"]
    for language in languages:
        table = TRANSLATIONS[language]
        assert "preview_offline_profiles_hidden" in table
        assert "preview_hotkey_shared_count" in table
        assert "{count}" in table["preview_offline_profiles_hidden"]
        assert "{hotkey}" in table["preview_hotkey_shared_count"]
