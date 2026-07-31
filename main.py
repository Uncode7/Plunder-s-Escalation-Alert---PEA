from __future__ import annotations

import argparse
import logging
import sys

from PySide6.QtWidgets import QApplication

from app.app_paths import log_path
from app.main_window import MainWindow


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

    configure_logging()
    app = QApplication(sys.argv)
    app.setApplicationName("PEA-Plunder's Escalation Alert")
    app.setApplicationVersion("0.5.0")
    app.setOrganizationName("Plunder Skol")
    app.setQuitOnLastWindowClosed(False)

    window = MainWindow(start_minimized=args.minimized)
    if not args.minimized:
        window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
