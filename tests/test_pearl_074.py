from __future__ import annotations

from pathlib import Path

from app.build_compat import PythonRuntimeInfo, should_warn_about_python_runtime
from app.pathfinder_webview import safe_browser_route

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_074_version_identity() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_074_safe_browser_route_strips_oauth_material_before_qt_state() -> None:
    value = "https://user:pass@pathfinder.eve-linknet.com/map/7?code=VERY_SECRET&state=ABC#token"
    assert safe_browser_route(value) == "https://pathfinder.eve-linknet.com/map/7"
    assert safe_browser_route("not a url") == ""


def test_074_browser_profile_is_webview_owned_and_not_touched_by_pearl() -> None:
    helper = source("app/pathfinder_webview.py")
    body = helper[helper.index("def pathfinder_browser_profile_dir"):helper.index("def safe_browser_route")]
    assert 'BROWSER_PROFILE_FOLDER = "PEARL-Pathfinder-WebView2"' in helper
    assert 'os.getenv("LOCALAPPDATA")' in body
    for forbidden in ("mkdir(", "read_text(", "write_text(", "iterdir(", "glob(", "rmtree("):
        assert forbidden not in body


def test_074_pearl_never_uses_cookie_password_or_token_storage_apis() -> None:
    text = source("app/pathfinder_widget.py") + source("app/pathfinder_webview.py")
    for forbidden in (
        "CookieManager", ".GetCookiesAsync", ".cookies(", ".set_cookie(",
        "PasswordVault", "password_value", "pathfinder_token", "pathfinder_password",
    ):
        assert forbidden not in text


def test_074_bridge_is_gated_to_map_before_evaluating_javascript() -> None:
    widget = source("app/pathfinder_widget.py")
    poll = widget[widget.index("def poll_snapshot"):widget.index("def _snapshot_received")]
    assert poll.index("if not self._current_page_is_pathfinder_map()") < poll.index("evaluate_js")
    snapshot = widget[widget.index("_PATHFINDER_SNAPSHOT_JS"):widget.index("def _webview_type")]
    assert "location.href" not in snapshot
    assert '"href"' not in snapshot


def test_074_stable_pythonnet_backend_replaces_crashing_wry_backend() -> None:
    requirements = source("requirements.txt")
    spec = source("PEARL.spec")
    checker = source("tools/check_build_environment.py")
    assert "qtwebview2==0.5.0" in requirements
    assert "pythonnet==3.1.0" in requirements
    assert "wryview" not in requirements
    assert "'pythonnet'" in spec and "'clr'" in spec
    assert "'wryview'" not in spec
    assert 'QTWEBVIEW2_VERSION = "0.5.0"' in checker
    assert 'PYTHONNET_VERSION = "3.1.0"' in checker


def test_074_webview_probe_is_disposable_staged_and_privacy_safe() -> None:
    helper = source("app/pathfinder_webview.py")
    assert "view.load_html(" in helper
    assert "tempfile.mkdtemp" in helper
    assert '_probe_stage("import")' in helper
    assert '_probe_stage("construct")' in helper
    assert '_probe_stage("event-loop")' in helper
    assert '_probe_stage("dom-loaded")' in helper
    assert "pathfinder_browser_profile_dir()" not in helper[helper.index("def run_webview_probe_child"):]


def test_074_sso_popup_stays_in_same_webview_profile_without_persisting_uri() -> None:
    widget = source("app/pathfinder_widget.py")
    hook = widget[widget.index("def _make_core_webview_hook"):widget.index("def _create_web_view")]
    assert "core_webview.NewWindowRequested += new_window_requested" in hook
    assert "args.Handled = True" in hook
    assert "sender.Navigate(target)" in hook
    assert "config.set" not in hook
    assert "logging." not in hook


def test_074_official_windows_runtime_is_exact_python_313_x64() -> None:
    checker = source("tools/check_build_environment.py")
    assert "REQUIRED_PYTHON = (3, 13)" in checker
    assert 'set "PY=py -3.13"' in source("install_requirements.bat")
    assert 'set "PY=py -3.13"' in source("build_exe.bat")
    assert "py -3.13 main.py" in source("run.bat")
    assert not should_warn_about_python_runtime(PythonRuntimeInfo(3, 13, 14, True), "")
    assert should_warn_about_python_runtime(PythonRuntimeInfo(3, 14, 6, True), "")


def test_074_pyinstaller_audit_requires_webview2_dotnet_payload_and_forbids_wry() -> None:
    audit = source("tools/check_webview2_bundle.py").lower()
    build = source("build_exe.bat")
    assert "microsoft.web.webview2.core.dll" in audit
    assert "microsoft.web.webview2.winforms.dll" in audit
    assert "webview2loader.dll" in audit
    assert "wryview" in audit
    assert "check_webview2_bundle.py" in build


def test_074_ansiblex_failure_logger_is_defined() -> None:
    main = source("app/main_window.py")
    assert "LOGGER = logging.getLogger(__name__)" in main
    assert main.index("LOGGER = logging.getLogger(__name__)") < main.index("LOGGER.warning")


def test_074_privacy_audit_is_part_of_install_and_build_workflow() -> None:
    audit = source("tools/check_pathfinder_privacy.py")
    assert "Pathfinder privacy audit: OK" in audit
    assert "check_pathfinder_privacy.py" in source("install_requirements.bat")
    assert "check_pathfinder_privacy.py" in source("build_exe.bat")
