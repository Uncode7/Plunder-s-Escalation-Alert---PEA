from __future__ import annotations

import os
import sys
from pathlib import Path

from .runtime_profile import DATA_FOLDER

APP_NAME = "PEARL"
APP_FOLDER = DATA_FOLDER
LEGACY_APP_FOLDER = "PlunderEscalationAlert"

def bundle_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent

def _base_data_dir() -> Path:
    base = os.getenv("LOCALAPPDATA") or os.getenv("APPDATA")
    return Path(base) if base else Path.home()

def _folder_path(folder: str) -> Path:
    base = _base_data_dir()
    return base / folder if os.getenv("LOCALAPPDATA") or os.getenv("APPDATA") else base / f".{folder}"

def user_data_dir() -> Path:
    path = _folder_path(APP_FOLDER)
    path.mkdir(parents=True, exist_ok=True)
    return path

def legacy_user_data_dir() -> Path:
    return _folder_path(LEGACY_APP_FOLDER)

def resource_path(*parts: str) -> Path:
    return bundle_root().joinpath(*parts)

def config_path() -> Path:
    return user_data_dir() / "config.json"

def legacy_config_path() -> Path:
    return legacy_user_data_dir() / "config.json"

def universe_data_path() -> Path:
    return user_data_dir() / "universe_data.json"

def legacy_universe_data_path() -> Path:
    return legacy_user_data_dir() / "universe_data.json"

def log_path() -> Path:
    return user_data_dir() / "pearl.log"

def crash_log_path() -> Path:
    return user_data_dir() / "pearl-crash.log"

def update_state_path() -> Path:
    return user_data_dir() / "update_state.json"

def teamwork_ledger_path() -> Path:
    return user_data_dir() / "teamwork_ledger.json"

def teamwork_backup_dir() -> Path:
    path = user_data_dir() / "teamwork_backups"
    path.mkdir(parents=True, exist_ok=True)
    return path

def teamwork_monthly_dir() -> Path:
    path = user_data_dir() / "teamwork_monthly"
    path.mkdir(parents=True, exist_ok=True)
    return path
