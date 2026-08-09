from __future__ import annotations

import sys
from pathlib import Path


FORBIDDEN = (
    "qtwebengine",
    "webengineprocess",
    "qt6webengine",
    "chromium",
)


def _candidate_tocs(build_root: Path) -> list[Path]:
    # PKG/EXE TOCs describe what is actually placed in the one-file executable.
    # Analysis TOCs also contain the configured excludes and would therefore
    # create false positives merely because PEARL explicitly excludes WebEngine.
    pearl_dir = build_root / "PEARL"
    return sorted(pearl_dir.glob("PKG-*.toc")) + sorted(pearl_dir.glob("EXE-*.toc"))


def find_forbidden_entries(paths: list[Path]) -> list[str]:
    hits: list[str] = []
    for path in paths:
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as error:
            hits.append(f"{path}: erro de leitura: {error}")
            continue
        for line in lines:
            lowered = line.lower()
            if any(token in lowered for token in FORBIDDEN):
                hits.append(f"{path.name}: {line.strip()[:500]}")
    return hits


def main() -> int:
    build_root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("build")
    paths = _candidate_tocs(build_root)
    if not paths:
        print("FALHA: TOC final do PyInstaller nao encontrado em build\\PEARL.")
        print("Execute esta auditoria somente depois de uma compilacao PyInstaller concluida.")
        return 1

    hits = find_forbidden_entries(paths)
    if hits:
        print("FALHA: o pacote final ainda contem artefatos Qt WebEngine/Chromium:")
        for hit in hits[:40]:
            print("  " + hit)
        if len(hits) > 40:
            print(f"  ... e mais {len(hits) - 40} entrada(s).")
        return 1

    print(f"Auditoria de tamanho Pathfinder: OK ({len(paths)} TOC(s), Qt WebEngine/Chromium ausente).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
