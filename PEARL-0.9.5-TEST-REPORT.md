# PEARL 0.9.5 — test report

## Automated validation

- `python -m compileall -q app tests main.py`: PASS
- Targeted 0.9.1/0.9.4/0.9.5 production regression set: **28 passed**
- Pytest suite available in this Linux environment: **624 passed**
- `tests/test_esi.py`: not collected here because PySide6 is not installed in this environment
- `tests/test_history.py`: not collected here because PySide6 is not installed in this environment
- `tools/audit_i18n.py`: PASS, 8 languages with **1399 identical keys**, no direct UI literal violations
- `tools/audit_source_paths.py`: PASS
- `tools/check_qt_symbol_imports.py`: PASS
- `tools/check_pathfinder_privacy.py`: PASS

## 0.9.5 regression coverage

Added coverage for:

- complete and partial ESI inventory pruning intermediate production branches;
- manual Acquired state pruning the same child branches;
- shared reaction demand remaining correctly aggregated after a different branch is supplied;
- station manufacturing material reductions;
- blueprint TE and multiplicative job-time reductions;
- station profile presets and manual rig/implant fields;
- separate Manufacturing/Reaction station selectors;
- wider inventory-location controls and favorite locations;
- Industry/Advanced Industry/Reactions skill endpoint and new authenticated ESI scope;
- SDE v2 activity-time cache;
- identical 0.9.5 translation overlay keys across all supported languages.

## Windows smoke test still required

The PySide6 station-profile dialog, live ESI skills/assets, row highlighting, location favorites and compiled Windows UI must be smoke-tested before public release.
