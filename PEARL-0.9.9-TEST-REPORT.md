# PEARL 0.9.9 test report

## Automated validation

- `python -m compileall -q app tests main.py`: PASS
- `PYTHONPATH=. pytest -q --ignore=tests/test_esi.py --ignore=tests/test_history.py`: **662 passed**
- Focused Production/market regressions: **15/15 passed**
- `tools/audit_i18n.py`: PASS, 8 languages with 1480 identical keys, 0 direct UI literal violations
- `tools/audit_source_paths.py`: PASS, 36 classified zero-reference definitions
- `tools/check_qt_symbol_imports.py`: PASS
- `tools/check_pathfinder_privacy.py`: PASS

## Environment limitation

`test_esi.py` and `test_history.py` remain excluded in this Linux validation environment because their normal collection requires the PySide6/Windows-oriented runtime used by the real PEARL build. Final UI behavior still requires the Windows smoke test described in the checklist.

## Current 0.9.9 focus

- Production > Resource Collection again exposes refined minerals, moon materials, ice products, gas, PI, exploration and other terminal inputs.
- Mining consumes the exact remaining `build_quantity` from those terminal inputs, so refined stock reduces raw mining targets proportionally after recalculation.
- Full production-chain copy is beside the base-input copy and preserves the Excel/EVE Multi-Buy `Item<TAB>Quantity` format.
- Lightweight Jita 4-4 estimates use batched Fuzzwork market aggregates in a background task, with a 5-minute in-memory quote cache.
- Existing wheel-safe dropdown, storage/manufacturing labels and clear-acquired-category behavior remain covered.
