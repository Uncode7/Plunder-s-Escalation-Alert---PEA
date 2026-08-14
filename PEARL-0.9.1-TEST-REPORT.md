# PEARL 0.9.1 test report

- `python -m compileall -q app tests`: PASS
- Targeted 0.9.1 production-chain regression set: 7 passed
- 0.9.0 + 0.9.1 targeted set: 19 passed
- Available automated suite in this container (excluding the two PySide6-dependent modules): 598 passed
- `tools/audit_i18n.py`: PASS, 8 languages, 1328 keys each, 0 direct UI literal violations
- `tools/audit_source_paths.py`: PASS
- `tools/check_pathfinder_privacy.py`: PASS
- `tools/check_qt_symbol_imports.py`: PASS

`tests/test_esi.py` and `tests/test_history.py` cannot be collected in this Linux container because PySide6 is not installed here. They remain part of the Windows/source validation workflow.

The 0.9.1 tests build a small synthetic SDE cache and verify recursive manufacturing/reaction expansion, aggregation of a shared reaction before run rounding, fixed output-per-run surplus, per-blueprint ME overrides, Tech II default ME 2, PI/base-leaf handling, market-group paths and compact product search.

The production downloader is implemented as a background first-use/update path with atomic SQLite replacement. This container cannot perform the real external SDE download, so the first live Fuzzwork download/cache build still requires the Windows smoke test in `PEARL-0.9.1-CHECKLIST.md`.
