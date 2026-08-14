# PEARL 0.9.4 — test report

## Automated validation

- `python -m compileall -q app tests`: PASS
- Targeted 0.9.1/0.9.3/0.9.4 regression set: **19 passed**
- Pytest suite available in this Linux environment: **610 passed**
- `tests/test_esi.py`: not collected here because PySide6 is not installed in this environment
- `tests/test_history.py`: not collected here because PySide6 is not installed in this environment
- `tools/audit_i18n.py`: PASS, 8 languages with **1367 identical keys**, no direct UI literal violations
- `tools/audit_source_paths.py`: PASS
- `tools/check_qt_symbol_imports.py`: PASS
- `tools/check_pathfinder_privacy.py`: PASS

## 0.9.4 regression coverage

Added coverage for:

- Production item/BP controls being moved into a separate modeless selection window.
- Result group tables reserving enough vertical height for approximately 8 visible rows.
- Compact item/product columns and complete `Used by` tooltip text.
- Manual acquired-state controls and persistent per-production-target state.
- Owned/Missing inventory columns in both Resource collection and Construction.
- Nested EVE assets being aggregated into their root station/structure/location.
- The authenticated character-assets endpoint and `esi-assets.read_assets.v1` scope.
- Manufacturing-character wiring from the shared PEARL ESI character list.
- Identical 0.9.4 translation overlay keys across all supported languages.

## Windows smoke test still required

The PySide6 layout, modeless selector, acquired buttons and real ESI asset/location results must be smoke-tested in the compiled Windows build before public release.
