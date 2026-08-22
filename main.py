from __future__ import annotations

import argparse
import atexit
import logging
import subprocess
import sys
from pathlib import Path


def _initialize_windows_ui_com_apartment() -> None:
    """Put the PEARL GUI thread in STA before Qt/Python.NET can touch COM."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        hr = int(ctypes.windll.ole32.CoInitializeEx(None, 0x2))  # COINIT_APARTMENTTHREADED
        if hr in (0, 1):  # S_OK / S_FALSE: balance this call at process exit.
            atexit.register(ctypes.windll.ole32.CoUninitialize)
    except Exception:
        # The isolated Pathfinder probe reports a precise COM-stage failure.
        # PEARL itself must remain startable even if COM initialization is unavailable.
        pass


_initialize_windows_ui_com_apartment()

# The probe must run before importing PySide6/MainWindow. This guarantees the
# disposable child reaches Python.NET/WebView2 with the intended UI COM model
# and without PEARL's normal GUI initialization influencing the test.
if "--pathfinder-webview-probe" in sys.argv:
    from app.pathfinder_webview import run_webview_probe_child

    raise SystemExit(run_webview_probe_child())

from PySide6.QtCore import QLockFile, QStandardPaths, QTimer
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication

from app import __version__
from app.app_paths import log_path
from app.crash_diagnostics import install_crash_diagnostics, runtime_marker
from app.update_manager import redirect_to_newer_local_build
from app.main_window import MainWindow
from app.splash import PearlSplash, SLAZANGER_SMT_URL
from app.config import ConfigStore
from app.translations import translate
from app.ui_theme import application_stylesheet
from app.runtime_profile import (
    PRODUCT_DISPLAY_NAME,
    SINGLE_INSTANCE_LOCK_NAME,
    SINGLE_INSTANCE_NAME,
)


RESTART_EXIT_CODE = 72

def notify_existing_instance() -> bool:
    socket = QLocalSocket()
    socket.connectToServer(SINGLE_INSTANCE_NAME)
    if not socket.waitForConnected(1_500):
        return False
    socket.write(b"show")
    socket.flush()
    socket.waitForBytesWritten(500)
    socket.disconnectFromServer()
    return True


def create_single_instance_server(app: QApplication) -> QLocalServer | None:
    QLocalServer.removeServer(SINGLE_INSTANCE_NAME)
    server = QLocalServer(app)
    return server if server.listen(SINGLE_INSTANCE_NAME) else None


def configure_logging() -> None:
    logging.basicConfig(
        filename=log_path(),
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        encoding="utf-8",
    )


def _restart_command() -> list[str]:
    if getattr(sys, "frozen", False):
        return [sys.executable, *[arg for arg in sys.argv[1:] if arg != "--pathfinder-webview-probe"]]
    return [sys.executable, str(Path(sys.argv[0]).resolve()), *[arg for arg in sys.argv[1:] if arg != "--pathfinder-webview-probe"]]




def main() -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--minimized", action="store_true")
    args, _unknown = parser.parse_known_args()

    if redirect_to_newer_local_build(__version__, sys.argv[1:]):
        return 0

    configure_logging()
    install_crash_diagnostics()
    runtime_marker("application_boot", version=__version__)
    runtime_marker("pathfinder_webview_backend", mode="lazy-pythonnet-webview2")

    app = QApplication(sys.argv)
    app.setApplicationName(PRODUCT_DISPLAY_NAME)
    app.setApplicationVersion(__version__)
    app.setOrganizationName("Plunder Skol")
    app.setQuitOnLastWindowClosed(False)
    # Apply PEARL's palette rules at QApplication scope.  Several dialogs and
    # item-view popups are top-level native windows on Windows and therefore do
    # not reliably inherit a MainWindow-only stylesheet under windowsvista.
    # Keeping the exact same QSS globally makes Win10/Win11 rendering stable.
    app.setStyleSheet(application_stylesheet())

    lock_directory = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.TempLocation
    )
    single_instance_lock = QLockFile(
        str(Path(lock_directory) / SINGLE_INSTANCE_LOCK_NAME)
    )
    if not single_instance_lock.tryLock(100):
        notify_existing_instance()
        return 0

    single_instance_server = create_single_instance_server(app)
    if single_instance_server is None:
        single_instance_lock.unlock()
        notify_existing_instance()
        return 0

    splash: PearlSplash | None = None
    if not args.minimized:
        splash_language = str(ConfigStore().get("language", "en") or "en")
        splash_credit = translate(
            splash_language,
            "splash_credit",
            url=SLAZANGER_SMT_URL,
        )
        splash = PearlSplash(splash_credit)
        runtime_marker("splash_show")
        splash.show_centered(app)

    runtime_marker("main_window_create_start")
    try:
        window = MainWindow(start_minimized=args.minimized)
    except BaseException:
        if splash is not None:
            splash.close()
        raise
    runtime_marker("main_window_create_done")

    def activate_primary_instance() -> None:
        if single_instance_server is not None:
            while single_instance_server.hasPendingConnections():
                connection = single_instance_server.nextPendingConnection()
                connection.waitForReadyRead(100)
                connection.readAll()
                connection.disconnectFromServer()
                connection.deleteLater()
        window.show_normal()

    if single_instance_server is not None:
        single_instance_server.newConnection.connect(activate_primary_instance)
    if not args.minimized:
        def reveal_main_window() -> None:
            window.show()
            window.raise_()
            window.activateWindow()
            if splash is not None:
                splash.close()

        # Splash covers real initialization only. Never add an artificial delay.
        QTimer.singleShot(0, reveal_main_window)
    runtime_marker("qt_event_loop_start")
    result = app.exec()
    runtime_marker("qt_event_loop_exit", code=result)
    if result == RESTART_EXIT_CODE:
        try:
            single_instance_server.close()
        except Exception:
            pass
        single_instance_lock.unlock()
        try:
            subprocess.Popen(_restart_command(), close_fds=True)
            return 0
        except OSError:
            logging.exception("PEARL restart launch failed")
            return 1
    return result


if __name__ == "__main__":
    raise SystemExit(main())
