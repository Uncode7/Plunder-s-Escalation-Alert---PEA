from __future__ import annotations

import importlib
import importlib.metadata
import sys
from typing import Iterable


REQUIRED_PYTHON = (3, 13)
MIN_PYSIDE6 = (6, 11, 0)
MIN_PYINSTALLER = (6, 21, 0)
QTWEBVIEW2_VERSION = "0.5.0"
PYTHONNET_VERSION = "3.1.0"


def _version_tuple(value: str) -> tuple[int, ...]:
    parts: list[int] = []
    for token in value.replace("-", ".").split("."):
        digits = "".join(ch for ch in token if ch.isdigit())
        if not digits:
            break
        parts.append(int(digits))
    return tuple(parts)


def _at_least(value: str, minimum: Iterable[int]) -> bool:
    target = tuple(minimum)
    current = _version_tuple(value)
    width = max(len(current), len(target))
    return current + (0,) * (width - len(current)) >= target + (0,) * (width - len(target))


def main() -> int:
    python_text = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print(f"Python {python_text}")
    missing = False
    if sys.version_info[:2] != REQUIRED_PYTHON:
        print("ERRO: PEARL 0.7.8 usa Python 3.13 como runtime oficial de build/teste.")
        print("Use os BATs com o Python Launcher (py -3.13).")
        missing = True
    if sys.maxsize <= 2**32:
        print("ERRO: use Python 3.13 de 64 bits.")
        missing = True

    requirements = (
        ("PySide6", MIN_PYSIDE6),
        ("PyInstaller", MIN_PYINSTALLER),
        ("requests", (2, 32, 0)),
    )
    for package, minimum in requirements:
        try:
            version = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            print(f"FALTA: {package}")
            missing = True
            continue
        minimum_text = ".".join(str(part) for part in minimum)
        status = "OK" if _at_least(version, minimum) else f"ATUALIZE para >= {minimum_text}"
        print(f"{package} {version}: {status}")
        if status != "OK":
            missing = True

    exact_requirements = (
        ("qtwebview2", QTWEBVIEW2_VERSION),
        ("pythonnet", PYTHONNET_VERSION),
    )
    for package, expected in exact_requirements:
        try:
            version = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            print(f"FALTA: {package}")
            missing = True
            continue
        status = "OK" if version == expected else f"USE exatamente {expected}"
        print(f"{package} {version}: {status}")
        if status != "OK":
            missing = True

    modules = (
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
        "qtpy",
        "qtwebview2",
    )
    for module_name in modules:
        try:
            module = importlib.import_module(module_name)
            if module_name == "qtwebview2" and not hasattr(module, "QtWebView2Widget"):
                raise ImportError("QtWebView2Widget ausente")
        except Exception as error:
            print(f"FALTA/ERRO DE IMPORT: {module_name}: {error}")
            missing = True
        else:
            print(f"{module_name}: OK")

    if missing:
        print()
        print("Execute install_requirements.bat usando Python 3.13 de 64 bits e tente novamente.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
