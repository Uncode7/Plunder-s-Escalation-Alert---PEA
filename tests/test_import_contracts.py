from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _bound_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.asname or alias.name.split(".", 1)[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    names.add(alias.asname or alias.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    names.add(target.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def test_esi_compatibility_exports_exist_statically() -> None:
    names = _bound_names(ROOT / "app" / "esi.py")
    assert "DEFAULT_ESI_CLIENT_ID" in names
    assert "DEFAULT_REDIRECT_URI" in names


@pytest.mark.skipif(importlib.util.find_spec("PySide6") is None, reason="PySide6 runtime unavailable")
def test_main_window_module_imports_cleanly() -> None:
    # Windows/build environments have PySide6 and must pass this direct import.
    from app.esi import DEFAULT_ESI_CLIENT_ID, DEFAULT_REDIRECT_URI
    import app.main_window as main_window

    assert main_window.DEFAULT_ESI_CLIENT_ID == DEFAULT_ESI_CLIENT_ID
    assert main_window.DEFAULT_REDIRECT_URI == DEFAULT_REDIRECT_URI
