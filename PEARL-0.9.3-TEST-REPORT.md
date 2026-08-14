# PEARL 0.9.3 — test report

## Automated validation

- `python -m compileall app tests`: PASS
- Pytest suite available in this Linux environment: **603 passed**
- `tests/test_esi.py`: not collected here because PySide6 is not installed in this environment
- `tests/test_history.py`: not collected here because PySide6 is not installed in this environment
- `tools/audit_i18n.py`: PASS, 8 languages with **1348 identical keys**, no direct UI literal violations
- `tools/audit_source_paths.py`: PASS
- `tools/check_qt_symbol_imports.py`: PASS
- `tools/check_pathfinder_privacy.py`: PASS

## 0.9.3 regression coverage

Added source-level regression coverage for:

- Resource collection and Construction being independent result views.
- Base-resource filtering using only terminal rows (`runs is None`).
- Manufacturing/Reaction filtering using only produced rows (`runs is not None`).
- Global base-list copy action.
- Per-category resource and construction copy actions.
- Construction table retaining required amount, runs, output/run, produced quantity, surplus and editable Manufacturing ME.
- Identical 0.9.3 translation overlay keys across all 8 supported languages.

## Windows smoke test still required

The grouped PySide6 layout and clipboard actions must be smoke-tested in the compiled Windows build before public release.
