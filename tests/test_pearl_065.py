from __future__ import annotations

from pathlib import Path

from app.build_compat import (
    PythonRuntimeInfo,
    RECOMMENDATION_ID,
    should_warn_about_python_runtime,
)

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_version_and_network_identity_are_065() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_python_313_is_the_exact_recommended_runtime_for_074() -> None:
    recommended = PythonRuntimeInfo(3, 13, 14, True)
    previous_failed_runtime = PythonRuntimeInfo(3, 14, 6, True)
    future = PythonRuntimeInfo(3, 15, 0, True)
    assert not should_warn_about_python_runtime(recommended, "")
    assert should_warn_about_python_runtime(previous_failed_runtime, "")
    assert should_warn_about_python_runtime(future, "")


def test_python_warning_can_be_persistently_dismissed_for_this_recommendation() -> None:
    mismatched = PythonRuntimeInfo(3, 14, 6, True)
    assert RECOMMENDATION_ID == "3.13-webview2"
    assert not should_warn_about_python_runtime(mismatched, RECOMMENDATION_ID)


def test_build_scripts_pin_python_313_x64() -> None:
    build = source("build_exe.bat")
    install = source("install_requirements.bat")
    run = source("run.bat")
    assert 'set "PY=py -3.13"' in build
    assert 'set "PY=py -3.13"' in install
    assert r"py -3.13 tools\check_build_environment.py" in run
    assert "py -3.13 main.py" in run
    assert "Python 3.13 de 64 bits" in build + install


def test_dependency_minimums_match_074_backend() -> None:
    runtime = source("requirements.txt")
    build = source("requirements-build.txt")
    assert "PySide6>=6.11,<7" in runtime
    assert "PyInstaller>=6.21,<7" in build


def test_startup_warning_has_requested_dont_show_again_behavior() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    translations = source("app/translations.py") + source("app/translations_100.py")
    assert "_show_build_python_warning_if_needed" in main
    assert '"build_python_warning_dismissed_recommendation": ""' in config
    assert '"build_python_warning_dont_show": "Não ver mais"' in translations
    assert "Esta versão foi compilada usando Python {version}" in translations
<<<<<<< HEAD
    assert "PEARL 1.1.0 é recomendado compilar usando Python 3.13" in translations
=======
    assert "PEARL 1.0.6 é recomendado compilar usando Python 3.13" in translations
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert 'self.config.set(' in main
    assert '"build_python_warning_dismissed_recommendation"' in main


def test_warning_explains_prebuilt_exe_does_not_require_local_python() -> None:
    translations = source("app/translations.py") + source("app/translations_100.py")
    readme = source("README.md")
    assert "não exige que o usuário tenha Python instalado" in translations
    assert "do **not** need Python installed" in readme


def test_battle_report_is_system_local_and_uses_real_standing_sides() -> None:
    killfeed = source("app/killfeed.py")
    main = source("app/main_window.py")
    translations = source("app/translations.py") + source("app/translations_100.py")
    assert "by_system" in killfeed
    assert "len(system_ids) == 1" in killfeed
    assert "parsed - first_time > window" in killfeed
    assert "_split_battle_report_losses" in main
    assert "_battle_report_matchup" in main
    assert '"battle_blues": "Aliados"' in translations
    assert '"battle_reds": "Hostis"' in translations
    assert '"battle_feed_side_counts"' in translations


def test_battle_report_and_main_tabs_are_more_readable() -> None:
    main = source("app/main_window.py")
    assert 'min(1320, available.width() - 60)' in main
    assert 'QSplitter(Qt.Orientation.Horizontal, dialog)' in main
    assert 'table.verticalHeader().setDefaultSectionSize(29)' in main
    assert 'self.tr("battle_isk")' in main
    assert 'self.tabs.tabBar().setObjectName("mainTabBar")' in main
    assert 'QTabBar#mainTabBar::tab' in main
    assert 'min-width: 138px' in main
    assert 'setTabToolTip' in main
