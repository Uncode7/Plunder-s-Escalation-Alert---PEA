from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = (ROOT / "app", ROOT / "main.py")


def python_files() -> list[Path]:
    files = list((ROOT / "app").rglob("*.py"))
    files.append(ROOT / "main.py")
    return sorted(files)


def imported_and_defined(tree: ast.AST) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.asname or alias.name.split(".", 1)[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                names.add(alias.asname or alias.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.add(node.id)
    return names


def qt_load_names(tree: ast.AST) -> set[str]:
    return {
        node.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Name)
        and isinstance(node.ctx, ast.Load)
        and len(node.id) > 1
        and node.id.startswith("Q")
        and node.id[1].isupper()
    }


def main() -> int:
    failures: list[str] = []
    checked = 0
    for path in python_files():
        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(path))
        except (OSError, SyntaxError) as error:
            failures.append(f"{path.relative_to(ROOT)}: parse error: {error}")
            continue
        used = qt_load_names(tree)
        if not used:
            continue
        checked += 1
        available = imported_and_defined(tree)
        missing = sorted(used - available)
        if missing:
            failures.append(f"{path.relative_to(ROOT)}: Qt names sem import/definicao: {', '.join(missing)}")

    if failures:
        print("Falha na auditoria estatica de imports Qt:")
        for failure in failures:
            print(" - " + failure)
        return 1
    print(f"Auditoria de imports Qt: OK ({checked} arquivo(s) com simbolos Qt)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
