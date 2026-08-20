from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_077_version_identity() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_077_webview2_frozen_lib_is_mirrored_to_meipass_root() -> None:
    spec = source("PEARL.spec")
    audit = source("tools/check_webview2_bundle.py")
    assert "get_package_paths('qtwebview2')" in spec
    assert "datas.append((str(_qtwebview2_lib), 'lib'))" in spec
    assert "qtwebview2/lib/" in spec
    assert "lib/microsoft.web.webview2.core.dll" in audit
    assert "lib/microsoft.web.webview2.winforms.dll" in audit
    assert "lib/runtimes/win-x64/native/webview2loader.dll" in audit


def test_077_frozen_probe_reports_lib_presence_to_build_bat() -> None:
    helper = source("app/pathfinder_webview.py")
    build = source("build_exe.bat")
    assert "PEARL_WEBVIEW_PROBE_REPORT" in helper
    assert 'frozen-lib:' in helper
    assert "PEARL_WEBVIEW_PROBE_REPORT" in build
    assert 'type "%PEARL_WEBVIEW_PROBE_REPORT%"' in build


def test_077_detached_map_is_removed_from_stack_and_forced_visible_on_attach() -> None:
    detached = source("app/detached_map.py")
    main = source("app/main_window.py")
    assert "def release_map_widget" in detached
    assert "self.map_holder.removeWidget(target)" in detached
    assert "window.release_map_widget(self.map_tool.view)" in main
    assert "self.map_tool.view.show()" in main
    assert "self.map_tool.view.viewport().show()" in main
    assert "QTimer.singleShot(0, finish_map_attach)" in main
