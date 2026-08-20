from __future__ import annotations

"""Static audit for intra-package ``from .module import name`` contracts.

This deliberately does not import PEARL modules, so it can run before Qt or other
runtime dependencies are loaded.  It catches accidental removal of compatibility
re-exports such as ``app.esi.DEFAULT_REDIRECT_URI``.
"""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"


def module_name(path: Path) -> str:
    rel = path.relative_to(APP)
    parts = list(rel.parts)
    if parts[-1] == "__init__.py":
        parts = parts[:-1]
    else:
        parts[-1] = Path(parts[-1]).stem
    return ".".join(parts)


def bound_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name):
                    names.add(target.id)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.asname or alias.name.split(".", 1)[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    names.add(alias.asname or alias.name)
    return names


def main() -> int:
    paths = sorted(APP.rglob("*.py"))
    trees: dict[str, ast.Module] = {}
    bindings: dict[str, set[str]] = {}
    path_for: dict[str, Path] = {}
    for path in paths:
        name = module_name(path)
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        trees[name] = tree
        bindings[name] = bound_names(tree)
        path_for[name] = path

    errors: list[str] = []
    for importer_name, tree in trees.items():
        importer_parts = importer_name.split(".") if importer_name else []
        importer_pkg = importer_parts[:-1] if importer_name else []
        # __init__.py represents a package, not a child module.
        if path_for[importer_name].name == "__init__.py":
            importer_pkg = importer_parts
        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom) or node.level <= 0:
                continue
            up = node.level - 1
            if up > len(importer_pkg):
                continue
            base = importer_pkg[: len(importer_pkg) - up] if up else importer_pkg
            suffix = node.module.split(".") if node.module else []
            target_name = ".".join(base + suffix)
            if target_name not in bindings:
                # Could be a package/external relative dependency not represented
                # by a single Python source file in this tree.
                continue
            available = bindings[target_name]
            for alias in node.names:
                if alias.name == "*":
                    continue
                if alias.name not in available:
                    src = path_for[importer_name].relative_to(ROOT)
                    dst = path_for[target_name].relative_to(ROOT)
                    errors.append(
                        f"{src}:{node.lineno}: imports {alias.name!r} from {target_name!r}, "
                        f"but {dst} does not bind that name"
                    )

    if errors:
        print("Intra-package import contract audit FAILED:")
        for error in errors:
            print(" -", error)
        return 1
    print(f"Intra-package import contract audit OK ({len(paths)} Python modules checked).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
