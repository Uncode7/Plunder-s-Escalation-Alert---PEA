from __future__ import annotations

import ast
from pathlib import Path
from string import Formatter
import subprocess
import sys

from app.translations import LANGUAGE_OPTIONS, TRANSLATIONS
from tools.audit_i18n import direct_ui_literals
from tools.audit_source_paths import unreferenced_definitions

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def fields(value: str) -> tuple[str, ...]:
    result: list[str] = []
    for _literal, field, _spec, _conversion in Formatter().parse(value):
        if field is not None:
            result.append(field.split(".", 1)[0].split("[", 1)[0])
    return tuple(sorted(result))


def test_version_is_082_for_runtime_build_and_docs() -> None:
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


def test_all_eight_translation_catalogs_have_identical_current_keysets() -> None:
    languages = [code for code, _label in LANGUAGE_OPTIONS]
    assert languages == ["pt-BR", "en", "es", "fr", "de", "it", "ru", "zh-CN"]
    en_keys = set(TRANSLATIONS["en"])
<<<<<<< HEAD
    assert len(en_keys) == 1570
=======
    assert len(en_keys) == 1504
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    for language in languages:
        assert set(TRANSLATIONS[language]) == en_keys


def test_every_translation_preserves_format_placeholders() -> None:
    en = TRANSLATIONS["en"]
    for language, table in TRANSLATIONS.items():
        for key, english_value in en.items():
            assert fields(table[key]) == fields(english_value), f"{language}:{key}"


def test_static_ui_audit_finds_no_direct_prose_bypassing_i18n() -> None:
    assert direct_ui_literals() == []


def test_full_catalog_i18n_audit_passes_not_only_literal_call_sites() -> None:
    result = subprocess.run(
        [sys.executable, "tools/audit_i18n.py"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "I18N AUDIT: OK" in result.stdout
    assert "direct UI literal violations: 0" in result.stdout


def test_pathfinder_loading_copy_is_polished_in_all_languages() -> None:
    expected = {
        "pt-BR": "Bem-vindo à integração do Pathfinder com o PEARL — carregando...",
        "en": "Welcome to PEARL's Pathfinder integration — loading...",
        "es": "Bienvenido a la integración de Pathfinder con PEARL — cargando...",
        "fr": "Bienvenue dans l’intégration Pathfinder de PEARL — chargement...",
        "de": "Willkommen bei der Pathfinder-Integration in PEARL — wird geladen...",
        "it": "Benvenuto nell’integrazione Pathfinder di PEARL — caricamento...",
        "ru": "Добро пожаловать в интеграцию Pathfinder с PEARL — загрузка...",
        "zh-CN": "欢迎使用 PEARL 的 Pathfinder 集成 — 正在加载...",
    }
    for language, text in expected.items():
        assert TRANSLATIONS[language]["pathfinder_webview_testing"] == text


def test_legacy_preview_intel_and_teamwork_labels_are_no_longer_english_fallbacks() -> None:
    en = TRANSLATIONS["en"]
    keys = {
        "navigation_favorite_target",
        "preview_toggle_all",
        "preview_crop_preset_top_left",
        "planner_detected_offers",
        "performance_ok",
        "map_kill_value",
        "intel_filter_trigger",
        "navigation_route_use_hybrid",
        "teamwork_history_pending_runs",
        "teamwork_history_recorded_loot",
    }
    for language in ("es", "fr", "de", "it", "ru", "zh-CN"):
        for key in keys:
            assert TRANSLATIONS[language][key] != en[key], f"{language}:{key}"


def test_high_confidence_dead_paths_removed_but_compatibility_shims_remain() -> None:
    main = source("app/main_window.py")
    preview = source("app/preview_tool.py")
    map_widget = source("app/map_tool/widget.py")
    for obsolete in (
        "def relocate_detached_map",
        "def start_map_attention",
        "def on_destination_sent",
        "def on_route_waypoints_sent",
        "def _format_cyno_route_plain",
    ):
        assert obsolete not in main
    assert "class ParsedHotkey" not in preview
    assert "def parse_hotkey" not in preview
    assert "def _draw_pharolux_route_suggestions" not in map_widget
    for compatibility in (
        "def _route_cyno_waypoints",
        "def _escalation_send_character",
        "def map_calculate_temporary_route",
        "def send_recommended_waypoints",
        "def send_set_destination",
    ):
        assert compatibility in main


def test_source_path_inventory_has_no_unclassified_zero_reference_definition() -> None:
    # The audit intentionally retains Qt callbacks, HTTP overrides and public/
    # compatibility helpers even when static call counting is zero.
    candidates = unreferenced_definitions()
<<<<<<< HEAD
    assert len(candidates) == 39
=======
    assert len(candidates) == 36
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    result = subprocess.run(
        [sys.executable, "tools/audit_source_paths.py"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "SOURCE-PATH AUDIT: OK" in result.stdout


def test_translation_catalog_modules_are_valid_python_and_do_not_import_qt() -> None:
    for relative in (
        "app/translations.py",
        "app/translations_082.py",
        "app/translations_082_catalog.py",
        "app/translations_083.py",
    ):
        text = source(relative)
        ast.parse(text, filename=relative)
        assert "PySide6" not in text
