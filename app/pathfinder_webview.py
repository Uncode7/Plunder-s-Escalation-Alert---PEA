from __future__ import annotations

import logging
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


from .runtime_profile import PATHFINDER_PROFILE_FOLDER

BROWSER_PROFILE_FOLDER = PATHFINDER_PROFILE_FOLDER
BROWSER_PROFILE_NAME = "PathfinderProfile"




def _probe_stage(message: str) -> None:
    line = f"PEARL_WEBVIEW_PROBE:{message}"
    try:
        print(line, flush=True)
    except Exception:
        pass
    report = str(os.getenv("PEARL_WEBVIEW_PROBE_REPORT", "") or "").strip()
    if report:
        try:
            Path(report).parent.mkdir(parents=True, exist_ok=True)
            with Path(report).open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")
        except OSError:
            pass

def pathfinder_browser_profile_dir() -> Path:
    """Return the dedicated WebView2-managed Pathfinder browser profile path.

    The path is outside PlunderPEARL/config.json and PEARL does not create,
    enumerate, read, copy, back up or export its contents. Microsoft WebView2
    owns the browser data stored there (cookies, local storage and session).
    """
    base_value = os.getenv("LOCALAPPDATA")
    if base_value:
        base = Path(base_value)
    elif os.name == "nt":
        base = Path.home() / "AppData" / "Local"
    else:
        base = Path.home() / ".local" / "share"
    return base / BROWSER_PROFILE_FOLDER / BROWSER_PROFILE_NAME


def safe_browser_route(value: object) -> str:
    """Strip query, fragment and user-info before PEARL keeps browser location state."""
    text = str(value or "").strip()
    if not text:
        return ""
    try:
        parsed = urlsplit(text)
    except ValueError:
        return ""
    scheme = parsed.scheme.casefold()
    host = parsed.hostname or ""
    if not scheme or not host:
        return ""
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"
    try:
        port = parsed.port
    except ValueError:
        return ""
    netloc = f"{host}:{port}" if port else host
    return urlunsplit((scheme, netloc, parsed.path or "/", "", ""))


def webview_probe_command() -> list[str]:
    if getattr(sys, "frozen", False):
        return [sys.executable, "--pathfinder-webview-probe"]
    return [sys.executable, str(Path(sys.argv[0]).resolve()), "--pathfinder-webview-probe"]


def _returncode_text(returncode: int) -> str:
    code = int(returncode)
    if os.name == "nt" or code > 255:
        return f"{code} (0x{code & 0xFFFFFFFF:08X})"
    return str(code)


def probe_webview_backend(timeout: float = 32.0) -> tuple[bool, str]:
    """Probe the Python.NET/WebView2 backend in a disposable process.

    The probe loads only about:blank with a temporary profile. It never touches
    the persistent Pathfinder browser profile or any authentication material.
    """
    try:
        env = os.environ.copy()
        env["QT_API"] = "pyside6"
        kwargs: dict[str, object] = {
            "stdout": subprocess.PIPE,
            "stderr": subprocess.PIPE,
            "text": True,
            "timeout": timeout,
            "check": False,
            "env": env,
        }
        if os.name == "nt":
            kwargs["creationflags"] = int(getattr(subprocess, "CREATE_NO_WINDOW", 0))
        result = subprocess.run(webview_probe_command(), **kwargs)
    except subprocess.TimeoutExpired:
        logging.warning("Pathfinder WebView2 probe timed out")
        return False, "timeout"
    except (OSError, subprocess.SubprocessError) as exc:
        logging.warning("Pathfinder WebView2 probe failed safely: %s", type(exc).__name__)
        return False, type(exc).__name__

    stage_lines = [
        line.strip()
        for line in str(result.stdout or "").splitlines()
        if line.strip().startswith("PEARL_WEBVIEW_PROBE:")
    ]
    stage = stage_lines[-1] if stage_lines else "PEARL_WEBVIEW_PROBE:no-stage"
    ok = int(result.returncode) == 0
    logging.info(
        "Pathfinder WebView2/pythonnet probe returncode=%s ok=%s stage=%s",
        _returncode_text(int(result.returncode)),
        ok,
        stage,
    )
    return ok, "ok" if ok else f"{_returncode_text(int(result.returncode))}; {stage}"


def run_webview_probe_child() -> int:
    """Render a real local HTML page in an isolated WebView2 process.

    PEARL 0.7.5 proved that the WebView2 host can be created on the target
    Windows machine, but waiting for qtwebview2's internal
    ``initialization_done`` signal produced a false negative: eager creation
    can complete before PEARL attaches that observer.  The public qtwebview2
    example treats ``domContentLoaded`` as the usable-page signal, so this
    probe now follows that documented lifecycle.  It renders only local HTML
    in a disposable profile and never touches Pathfinder authentication data.
    """
    os.environ["QT_API"] = "pyside6"

    com_initialized = False
    ctypes = None
    if os.name == "nt":
        _probe_stage("com-sta")
        try:
            import ctypes as _ctypes

            ctypes = _ctypes
            hr = int(ctypes.windll.ole32.CoInitializeEx(None, 0x2))
            if hr in (0, 1):
                com_initialized = True
            elif (hr & 0xFFFFFFFF) == 0x80010106:
                _probe_stage("com-apartment-mismatch")
                return 24
            else:
                _probe_stage(f"com-error:0x{hr & 0xFFFFFFFF:08X}")
                return 25
        except BaseException as exc:
            _probe_stage(f"com-error:{type(exc).__name__}")
            return 25

    if getattr(sys, "frozen", False):
        frozen_lib = Path(getattr(sys, "_MEIPASS", "")) / "lib"
        required = (
            frozen_lib / "Microsoft.Web.WebView2.Core.dll",
            frozen_lib / "Microsoft.Web.WebView2.WinForms.dll",
            frozen_lib / "runtimes" / "win-x64" / "native" / "WebView2Loader.dll",
        )
        _probe_stage("frozen-lib:" + ("ok" if all(path.is_file() for path in required) else "missing"))

    _probe_stage("import")
    try:
        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget
        from qtwebview2 import QtWebView2Widget
    except BaseException as exc:
        _probe_stage(f"import-error:{type(exc).__name__}")
        if com_initialized and ctypes is not None:
            try:
                ctypes.windll.ole32.CoUninitialize()
            except Exception:
                pass
        return 20

    app = None
    host = None
    view = None
    profile_dir = tempfile.mkdtemp(prefix="PEARL-WebView2-Probe-")
    state = {"code": 22}
    try:
        _probe_stage("construct")
        app = QApplication([sys.argv[0], "--pathfinder-webview-probe-child"])
        app.setApplicationName("PEARL Pathfinder WebView2 Probe")
        app.setQuitOnLastWindowClosed(False)
        host = QWidget()
        host.setWindowTitle("PEARL WebView2 Probe")
        host.resize(220, 140)
        # A real native top-level HWND is required by WebView2.  Keep that
        # disposable probe host off-screen so the user does not see a black
        # test window flash beside PEARL.
        host.move(-32000, -32000)
        layout = QVBoxLayout(host)
        layout.setContentsMargins(0, 0, 0, 0)

        view = QtWebView2Widget(
            parent=host,
            user_data_folder=profile_dir,
            no_local_storage=False,
            debug=False,
            context_menus=False,
            handle_new_window=False,
            fullscreen_support=False,
        )
        layout.addWidget(view)

        def dom_loaded() -> None:
            if state["code"] != 0:
                state["code"] = 0
                _probe_stage("dom-loaded")
                QTimer.singleShot(0, app.quit)

        def load_probe_page() -> None:
            _probe_stage("load-local-html")
            try:
                view.load_html(
                    "<!doctype html><html><head><meta charset='utf-8'></head>"
                    "<body><div id='pearl-webview2-probe'>PEARL WebView2 probe</div></body></html>"
                )
            except BaseException as exc:
                state["code"] = 23
                _probe_stage(f"load-error:{type(exc).__name__}")
                QTimer.singleShot(0, app.quit)

        def timed_out() -> None:
            if state["code"] == 22:
                _probe_stage("dom-timeout")
                app.quit()

        view.bridge.domContentLoaded.connect(dom_loaded)
        host.show()
        _probe_stage("host-shown")
        QTimer.singleShot(0, load_probe_page)
        QTimer.singleShot(25_000, timed_out)
        _probe_stage("event-loop")
        app.exec()
        if view is not None:
            view.close()
        if host is not None:
            host.close()
        app.processEvents()
        return int(state["code"])
    except BaseException as exc:
        _probe_stage(f"runtime-error:{type(exc).__name__}")
        return 21
    finally:
        try:
            if view is not None:
                view.close()
            if host is not None:
                host.close()
        except Exception:
            pass
        shutil.rmtree(profile_dir, ignore_errors=True)
        if com_initialized and ctypes is not None:
            try:
                ctypes.windll.ole32.CoUninitialize()
            except Exception:
                pass

