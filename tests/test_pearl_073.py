from __future__ import annotations

from pathlib import Path

from app.pathfinder import is_pathfinder_map_url

ROOT = Path(__file__).resolve().parents[1]


def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_073_version_identity() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_073_browser_profile_is_local_and_separate_from_pearl_config() -> None:
    helper = source("app/pathfinder_webview.py")
    assert 'BROWSER_PROFILE_FOLDER = "PEARL-Pathfinder-WebView2"' in helper
    assert 'BROWSER_PROFILE_NAME = "PathfinderProfile"' in helper
    assert 'os.getenv("LOCALAPPDATA")' in helper
    assert 'os.getenv("APPDATA")' not in helper
    assert "PlunderPEARL/config.json" in helper
    assert "mkdir(" not in helper[helper.index("def pathfinder_browser_profile_dir"):helper.index("def safe_browser_route")]


def test_073_persistent_session_is_owned_by_webview_profile_not_config() -> None:
    widget = source("app/pathfinder_widget.py")
    config = source("app/config.py")
    assert "user_data_folder=str(pathfinder_browser_profile_dir())" in widget
    assert "no_local_storage=False" in widget
    assert "incognito" not in widget
    assert "pathfinder_browser_profile_dir()" in widget
    for secret_key in ("pathfinder_password", "pathfinder_cookie", "pathfinder_token", "pathfinder_auth"):
        assert secret_key not in config


def test_073_pearl_never_uses_browser_cookie_or_password_apis() -> None:
    text = source("app/pathfinder_widget.py") + source("app/pathfinder_webview.py")
    forbidden = (
        ".cookies(",
        ".cookies_for_url(",
        ".set_cookie(",
        ".delete_cookie(",
        "CookieManager",
        "PasswordVault",
        "password_value",
    )
    for token in forbidden:
        assert token not in text


def test_073_bridge_only_runs_on_exact_https_pathfinder_map_origin() -> None:
    assert is_pathfinder_map_url(
        "https://pathfinder.eve-linknet.com/map/123", "https://pathfinder.eve-linknet.com"
    )
    assert is_pathfinder_map_url(
        "https://pathfinder.eve-linknet.com/map", "https://pathfinder.eve-linknet.com/"
    )
    assert not is_pathfinder_map_url(
        "https://login.eveonline.com/v2/oauth/authorize", "https://pathfinder.eve-linknet.com"
    )
    assert not is_pathfinder_map_url(
        "https://pathfinder.eve-linknet.com/login", "https://pathfinder.eve-linknet.com"
    )
    assert not is_pathfinder_map_url(
        "http://pathfinder.eve-linknet.com/map/123", "https://pathfinder.eve-linknet.com"
    )
    assert not is_pathfinder_map_url(
        "https://evil.example/map/123", "https://pathfinder.eve-linknet.com"
    )


def test_073_bridge_guard_precedes_any_map_javascript() -> None:
    widget = source("app/pathfinder_widget.py")
    poll = widget[widget.index("def poll_snapshot"):widget.index("def _snapshot_received")]
    assert poll.index("if not self._current_page_is_pathfinder_map()") < poll.index("evaluate_js")
    assert "location.href" not in widget
    assert '"href"' not in widget[widget.index("_PATHFINDER_SNAPSHOT_JS"):widget.index("def _webview_type") ]


def test_073_probe_is_lazy_disposable_and_not_cached_for_hours() -> None:
    main = source("main.py")
    helper = source("app/pathfinder_webview.py")
    widget = source("app/pathfinder_widget.py")
    assert "probe_webview_backend" not in main
    assert "run_webview_probe_child" in main
    assert "subprocess.run(webview_probe_command()" in helper
    assert "tempfile.mkdtemp" in helper
    assert "view.load_html(" in helper
    assert "user_data_folder=profile_dir" in helper
    assert "threading.Thread" in widget
    assert "checked_at" not in helper
    assert "WEBVIEW_PROBE_FILE" not in helper


def test_073_sso_popup_is_kept_inside_same_embedded_profile() -> None:
    widget = source("app/pathfinder_widget.py")
    assert "core_webview.NewWindowRequested += new_window_requested" in widget
    assert "args.Handled = True" in widget
    assert "sender.Navigate(target)" in widget
    assert "safe_browser_route" in widget


def test_073_lightweight_webview_dependencies_are_pinned_and_webengine_excluded() -> None:
    requirements = source("requirements.txt")
    checker = source("tools/check_build_environment.py")
    spec = source("PEARL.spec")
    assert "qtwebview2==0.5.0" in requirements
    assert "pythonnet==3.1.0" in requirements
    assert "wryview" not in requirements
    assert 'QTWEBVIEW2_VERSION = "0.5.0"' in checker
    assert 'PYTHONNET_VERSION = "3.1.0"' in checker
    assert "'qtwebview2'" in spec
    assert "'pythonnet'" in spec
    assert "'wryview'" not in spec
    assert "'PySide6.QtWebEngineCore'" in spec
    assert "_drop_webengine" in spec


def test_073_private_browser_profile_is_not_exported_by_pearl_diagnostics_or_backups() -> None:
    main_window = source("app/main_window.py")
    app_paths = source("app/app_paths.py")
    helper = source("app/pathfinder_webview.py")
    assert "BROWSER_PROFILE_FOLDER" in helper
    assert "pathfinder_browser_profile_dir" not in main_window
    assert "PEARL-Pathfinder-WebView2" not in main_window
    assert "PEARL-Pathfinder-WebView2" not in app_paths
