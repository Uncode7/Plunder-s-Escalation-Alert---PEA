from __future__ import annotations

import faulthandler
import os
import sys
import threading
from datetime import datetime
from pathlib import Path
from typing import TextIO

from PySide6 import __version__ as PYSIDE_VERSION
from PySide6.QtCore import QtMsgType, qInstallMessageHandler, qVersion

from .app_paths import crash_log_path


_STREAM: TextIO | None = None
_INSTALLED = False
_PREVIOUS_SYS_EXCEPTHOOK = sys.excepthook
_PREVIOUS_THREAD_EXCEPTHOOK = getattr(threading, "excepthook", None)


def _timestamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _write(line: str) -> None:
    stream = _STREAM
    if stream is None:
        return
    try:
        stream.write(f"{_timestamp()} | {line}\n")
        stream.flush()
    except Exception:
        pass


def runtime_marker(name: str, **values: object) -> None:
    """Persist a small breadcrumb before native/Qt-sensitive operations."""
    if values:
        details = " ".join(f"{key}={value!r}" for key, value in values.items())
        _write(f"MARK | {name} | {details}")
    else:
        _write(f"MARK | {name}")


def _qt_message_handler(mode, context, message: str) -> None:  # type: ignore[no-untyped-def]
    try:
        label = QtMsgType(mode).name
    except Exception:
        label = str(mode)
    location = ""
    try:
        file_name = str(getattr(context, "file", "") or "")
        line = int(getattr(context, "line", 0) or 0)
        function = str(getattr(context, "function", "") or "")
        if file_name or line or function:
            location = f" | {file_name}:{line} {function}".rstrip()
    except Exception:
        pass
    _write(f"QT {label} | {message}{location}")


def _sys_excepthook(exc_type, exc_value, exc_traceback) -> None:  # type: ignore[no-untyped-def]
    _write(f"PYTHON UNCAUGHT | {getattr(exc_type, '__name__', exc_type)}: {exc_value}")
    stream = _STREAM
    if stream is not None:
        try:
            import traceback
            traceback.print_exception(exc_type, exc_value, exc_traceback, file=stream)
            stream.flush()
        except Exception:
            pass
    try:
        _PREVIOUS_SYS_EXCEPTHOOK(exc_type, exc_value, exc_traceback)
    except Exception:
        pass


def _thread_excepthook(args) -> None:  # type: ignore[no-untyped-def]
    _write(
        "THREAD UNCAUGHT | "
        f"thread={getattr(getattr(args, 'thread', None), 'name', '?')!r} "
        f"{getattr(getattr(args, 'exc_type', None), '__name__', '?')}: "
        f"{getattr(args, 'exc_value', '')}"
    )
    stream = _STREAM
    if stream is not None:
        try:
            import traceback
            traceback.print_exception(
                args.exc_type, args.exc_value, args.exc_traceback, file=stream
            )
            stream.flush()
        except Exception:
            pass
    if _PREVIOUS_THREAD_EXCEPTHOOK is not None:
        try:
            _PREVIOUS_THREAD_EXCEPTHOOK(args)
        except Exception:
            pass


def install_crash_diagnostics() -> Path:
    """Install persistent Python, Qt and Windows-native crash diagnostics."""
    global _STREAM, _INSTALLED
    target = crash_log_path()
    if _INSTALLED:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    _STREAM = target.open("a", encoding="utf-8", buffering=1)
    _INSTALLED = True
    _write(
        "START | "
        f"pid={os.getpid()} python={sys.version.split()[0]} "
        f"pyside={PYSIDE_VERSION} qt={qVersion()} "
        f"frozen={bool(getattr(sys, 'frozen', False))}"
    )
    try:
        faulthandler.enable(file=_STREAM, all_threads=True)
        _write("FAULTHANDLER | enabled")
    except Exception as exc:
        _write(f"FAULTHANDLER | failed: {exc}")
    sys.excepthook = _sys_excepthook
    if hasattr(threading, "excepthook"):
        threading.excepthook = _thread_excepthook
    try:
        qInstallMessageHandler(_qt_message_handler)
        _write("QT_HANDLER | installed")
    except Exception as exc:
        _write(f"QT_HANDLER | failed: {exc}")
    return target
