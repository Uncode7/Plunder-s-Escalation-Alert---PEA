# PEARL 1.1.0 — Test Report

- Python compileall: PASS
- Pytest (excluding the two direct PySide runtime-only modules): 764 passed, 1 skipped
- Intra-package import contracts: PASS, 83 modules
- Qt symbol imports: PASS, 16 files
- Pathfinder privacy audit: PASS
- i18n audit: PASS, 1,570 keys in each of 8 languages, 0 direct UI literal violations
- Source-path audit: PASS, all zero-reference definitions classified
- ESI settings: byte-identical to 1.0.12, 14 scopes

The skipped runtime smoke test requires PySide6/Windows, which is unavailable in this environment. Real EVE foreground/input latency must still be validated on Windows.
