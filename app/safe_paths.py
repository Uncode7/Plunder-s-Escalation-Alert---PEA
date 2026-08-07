from __future__ import annotations

import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

APP_TEMP_FOLDER = "PEARL"
TEMP_MARKER = ".pea_temp_directory"


def app_temp_root() -> Path:
    """Return the only directory where PEARL may create removable temp trees."""
    return (Path(tempfile.gettempdir()) / APP_TEMP_FOLDER).resolve()


def create_app_temp_dir(prefix: str) -> Path:
    if not prefix or any(separator in prefix for separator in ("/", "\\")):
        raise ValueError("Temporary directory prefix must be a simple name.")
    root = app_temp_root()
    root.mkdir(parents=True, exist_ok=True)
    target = Path(tempfile.mkdtemp(prefix=prefix, dir=root)).resolve()
    (target / TEMP_MARKER).write_text(prefix, encoding="utf-8")
    return target


def validate_app_temp_dir(path: str | Path, expected_prefix: str) -> Path:
    """Refuse deletion unless the target is an app-created, marked child directory."""
    target = Path(path).resolve()
    root = app_temp_root()
    if target == root or target.parent != root:
        raise ValueError(f"Refusing to delete path outside PEARL temp root: {target}")
    if not target.name.startswith(expected_prefix):
        raise ValueError(f"Unexpected PEARL temp directory name: {target.name}")
    marker = target / TEMP_MARKER
    try:
        marker_value = marker.read_text(encoding="utf-8")
    except OSError as error:
        raise ValueError(f"PEARL temp marker is missing: {target}") from error
    if marker_value != expected_prefix:
        raise ValueError(f"PEARL temp marker does not match: {target}")
    return target


def safe_remove_app_temp_dir(path: str | Path, expected_prefix: str) -> None:
    target = validate_app_temp_dir(path, expected_prefix)
    shutil.rmtree(target)


@contextmanager
def app_temporary_directory(prefix: str) -> Iterator[Path]:
    target = create_app_temp_dir(prefix)
    try:
        yield target
    finally:
        if target.exists():
            safe_remove_app_temp_dir(target, prefix)
