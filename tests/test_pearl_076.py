from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_076_version_identity() -> None:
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


def test_076_probe_proves_dom_render_instead_of_internal_init_signal() -> None:
    helper = source("app/pathfinder_webview.py")
    probe = helper[helper.index("def run_webview_probe_child"): ]
    assert "view.bridge.domContentLoaded.connect(dom_loaded)" in probe
    assert "view.load_html(" in probe
    assert '_probe_stage("dom-loaded")' in probe
    assert '_probe_stage("dom-timeout")' in probe
    assert ".initialization_done.connect" not in probe
    assert "lazyload=False" not in probe


def test_076_probe_host_is_real_but_kept_offscreen() -> None:
    helper = source("app/pathfinder_webview.py")
    probe = helper[helper.index("def run_webview_probe_child"): ]
    assert "host = QWidget()" in probe
    assert "parent=host" in probe
    assert "layout.addWidget(view)" in probe
    assert "host.move(-32000, -32000)" in probe
    assert "host.show()" in probe


def test_076_probe_stays_disposable_and_auth_blind() -> None:
    helper = source("app/pathfinder_webview.py")
    probe = helper[helper.index("def run_webview_probe_child"): ]
    assert "tempfile.mkdtemp" in probe
    assert "pathfinder_browser_profile_dir()" not in probe
    for forbidden in ("CookieManager", "GetCookiesAsync", "password", "oauth", "token"):
        assert forbidden.casefold() not in probe.casefold() or forbidden == "oauth" and "authentication data" in probe


def test_076_real_pathfinder_marks_ready_on_dom_load() -> None:
    widget = source("app/pathfinder_widget.py")
    create = widget[widget.index("def _create_web_view"):widget.index("def _mark_browser_ready")]
    dom = widget[widget.index("def _on_dom_loaded"):widget.index("def _history_navigation")]
    assert "initialization_done" not in create
    assert "lazyload=False" not in create
    assert "view.bridge.domContentLoaded.connect(self._on_dom_loaded)" in create
    assert dom.index("self._mark_browser_ready()") < dom.index("self._loaded = True")


def test_076_companion_view_uses_same_documented_lazy_lifecycle() -> None:
    widget = source("app/pathfinder_widget.py")
    companion = widget[widget.index("def create_companion_view"):widget.index("def retranslate_ui")]
    assert "lazyload=False" not in companion
    assert "user_data_folder=str(pathfinder_browser_profile_dir())" in companion
