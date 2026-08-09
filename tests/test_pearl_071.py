from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_071_pathfinder_explains_separate_esi_login() -> None:
    widget = source("app/pathfinder_widget.py")
    translations = source("app/translations.py")
    assert "pathfinder_login_notice" in widget
    assert "pathfinder_status_login_required" in widget
    assert "login_required" in widget
    assert "login ESI" in translations or "ESI login" in translations


def test_071_uses_native_webview2_path_not_qt_webengine() -> None:
    widget = source("app/pathfinder_widget.py")
    helper = source("app/pathfinder_webview.py")
    main = source("main.py")
    spec = source("PEARL.spec")
    assert "QtWebView2Widget" in widget
    assert "qtwebview2" in widget
    assert "qtwebview2==0.5.0" in source("requirements.txt")
    assert "pythonnet==3.1.0" in source("requirements.txt")
    assert "wryview" not in source("requirements.txt")
    assert 'QT_WEBVIEW_PLUGIN' not in main
    assert '--pathfinder-webview-probe' in main
    assert 'PEARL_PATHFINDER_WEBVIEW_READY' not in main
    assert "webengine_excludes" in spec
    assert "_drop_webengine" in spec
    assert "PySide6.QtWebView" in spec  # explicitly excluded
    assert "PySide6.QtWebEngineWidgets" not in widget


def test_071_webview_bridge_still_reads_pathfinder_frontend() -> None:
    widget = source("app/pathfinder_widget.py")
    for token in (
        "getCurrentMapData",
        "getCurrentCharacterId",
        "getCurrentLocationData",
        "evaluate_js",
        "create_companion_view",
    ):
        assert token in widget


def test_071_build_checker_requires_qt_611_webview() -> None:
    requirements = source("requirements.txt")
    checker = source("tools/check_build_environment.py")
    assert "PySide6>=6.11,<7" in requirements
    assert "PySide6-Addons>=6.11,<7" in requirements
    assert "qtwebview2==0.5.0" in requirements
    assert "pythonnet==3.1.0" in requirements
    assert "wryview" not in requirements
    assert "MIN_PYSIDE6 = (6, 11, 0)" in checker
    assert '"qtwebview2"' in checker
    assert '"pythonnet"' in checker
    assert "wryview" not in checker
    assert "QtWebEngine" not in checker


def test_071_build_uses_current_pyinstaller_and_audits_webengine_payload() -> None:
    build_requirements = source("requirements-build.txt")
    checker = source("tools/check_build_environment.py")
    build_bat = source("build_exe.bat")
    audit = source("tools/check_no_webengine_bundle.py")
    assert "PyInstaller>=6.21,<7" in build_requirements
    assert "MIN_PYINSTALLER = (6, 21, 0)" in checker
    assert "check_no_webengine_bundle.py" in build_bat
    assert "Tamanho final:" in build_bat
    assert "PKG-*.toc" in audit and "EXE-*.toc" in audit
    assert "qtwebengine" in audit.lower() and "chromium" in audit.lower()


def test_071_login_detection_checks_path_before_requirejs() -> None:
    widget = source("app/pathfinder_widget.py")
    pathfinder = source("app/pathfinder.py")
    poll = widget[widget.index("def poll_snapshot"):widget.index("def _snapshot_received")]
    path_check = poll.index("if not self._current_page_is_pathfinder_map()")
    require_check = widget.index("if (typeof require !== 'function')")
    evaluate = poll.index("evaluate_js")
    assert path_check < evaluate
    assert require_check >= 0
    assert 'path == "/map" or path.startswith("/map/")' in pathfinder
    assert 'self._update_status("login_required")' in poll


def test_071_native_backend_is_probed_in_child_and_not_forced_by_env() -> None:
    main = source("main.py")
    helper = source("app/pathfinder_webview.py")
    widget = source("app/pathfinder_widget.py")
    assert 'QT_WEBVIEW_PLUGIN' not in main
    assert "run_webview_probe_child" in main
    assert "probe_webview_backend" not in main
    assert "subprocess.run(webview_probe_command()" in helper
    assert "run_webview_probe_child" in helper
    assert "threading.Thread" in widget
    assert 'PEARL_PATHFINDER_WEBVIEW_READY' not in main
