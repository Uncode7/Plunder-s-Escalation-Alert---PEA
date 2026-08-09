from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_075_probe_mirrors_qtwebview2_hosted_widget_lifecycle() -> None:
    helper = source("app/pathfinder_webview.py")
    probe = helper[helper.index("def run_webview_probe_child"):]
    assert "QVBoxLayout" in probe
    assert "host = QWidget()" in probe
    assert "parent=host" in probe
    assert "layout.addWidget(view)" in probe
    assert "host.show()" in probe
    assert "lazyload=False" not in probe
    assert "view.bridge.domContentLoaded.connect(dom_loaded)" in probe
    assert "host.move(-32000, -32000)" in probe
    assert "25_000" in probe
    assert "pathfinder_browser_profile_dir()" not in probe


def test_075_probe_initializes_com_sta_before_pythonnet_imports() -> None:
    helper = source("app/pathfinder_webview.py")
    probe = helper[helper.index("def run_webview_probe_child"):]
    assert "CoInitializeEx(None, 0x2)" in probe
    assert probe.index("CoInitializeEx(None, 0x2)") < probe.index("from qtwebview2 import QtWebView2Widget")
    assert '_probe_stage("com-apartment-mismatch")' in probe
    assert "CoUninitialize" in probe


def test_075_real_pathfinder_uses_documented_lazy_lifecycle() -> None:
    widget = source("app/pathfinder_widget.py")
    create = widget[widget.index("def _create_web_view"):widget.index("def _mark_browser_ready")]
    assert "QtWebView2Widget(" in create
    assert "parent=self.web_host" in create
    assert "lazyload=False" not in create
    assert "initialization_done" not in create
    assert "view.bridge.domContentLoaded.connect(self._on_dom_loaded)" in create
    assert "user_data_folder=str(pathfinder_browser_profile_dir())" in create


def test_075_requirements_and_build_run_real_backend_probes() -> None:
    install = source("install_requirements.bat")
    build = source("build_exe.bat")
    diagnostic = source("test_pathfinder_webview.bat")
    assert "--pathfinder-webview-probe" in install
    assert "--pathfinder-webview-probe" in build
    assert "dist\\PEARL.exe --pathfinder-webview-probe" in build
    assert "--pathfinder-webview-probe" in diagnostic


def test_075_probe_never_uses_persistent_pathfinder_profile() -> None:
    helper = source("app/pathfinder_webview.py")
    probe = helper[helper.index("def run_webview_probe_child"):]
    assert "tempfile.mkdtemp" in probe
    assert "view.load_html(" in probe
    assert '_probe_stage("dom-loaded")' in probe
    assert "pathfinder_browser_profile_dir()" not in probe
    assert "CookieManager" not in probe


def test_075_main_sets_sta_and_handles_probe_before_pyside_imports() -> None:
    main = source("main.py")
    sta = main.index("_initialize_windows_ui_com_apartment()")
    early_probe = main.index('if "--pathfinder-webview-probe" in sys.argv:')
    pyside = main.index("from PySide6.QtCore")
    assert sta < early_probe < pyside
    assert "CoInitializeEx(None, 0x2)" in main[:pyside]
    assert "run_webview_probe_child" in main[early_probe:pyside]
