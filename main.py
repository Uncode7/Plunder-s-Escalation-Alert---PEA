from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from PySide6.QtCore import QLockFile, QStandardPaths
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication

from app import __version__
from app.app_paths import log_path
from app.crash_diagnostics import install_crash_diagnostics, runtime_marker
from app.update_manager import redirect_to_newer_local_build
from app.main_window import MainWindow


SINGLE_INSTANCE_NAME = "PEARL-Plunders-Escalation-Alerts-Routes-Locals"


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


def main() -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--minimized", action="store_true")
    args, _unknown = parser.parse_known_args()

    if redirect_to_newer_local_build(__version__, sys.argv[1:]):
        return 0

    configure_logging()
    install_crash_diagnostics()
    runtime_marker("application_boot", version=__version__)
    app = QApplication(sys.argv)
    app.setApplicationName("PEARL - Plunder's Escalation Alerts, Routes and Locals")
    app.setApplicationVersion(__version__)
    app.setOrganizationName("Plunder Skol")
    app.setQuitOnLastWindowClosed(False)

    lock_directory = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.TempLocation
    )
    single_instance_lock = QLockFile(
        str(Path(lock_directory) / "pearl-single-instance.lock")
    )
    if not single_instance_lock.tryLock(100):
        notify_existing_instance()
        return 0

    single_instance_server = create_single_instance_server(app)
    if single_instance_server is None:
        single_instance_lock.unlock()
        notify_existing_instance()
        return 0

    runtime_marker("main_window_create_start")
    window = MainWindow(start_minimized=args.minimized)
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
        window.show()
    runtime_marker("qt_event_loop_start")
    result = app.exec()
    runtime_marker("qt_event_loop_exit", code=result)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
