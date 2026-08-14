# PEARL 0.9.0 test report

- `python -m compileall -q app tests`: PASS
- Targeted 0.9.0 regional-gate/map/Industrial Works/onboarding regression set: 12 passed
- Available automated suite in this container (excluding the two PySide6-dependent modules): 591 passed
- `tools/audit_i18n.py`: PASS, 8 languages, 1282 keys each, 0 direct UI literal violations
- `tools/audit_source_paths.py`: PASS
- `tools/check_pathfinder_privacy.py`: PASS
- `tools/check_qt_symbol_imports.py`: PASS

`tests/test_esi.py` and `tests/test_history.py` cannot be collected in this Linux container because PySide6 is not installed here. They remain part of the Windows/source validation workflow.

Regional-gate behavior is covered with a route that is impossible at an ordinary-gate budget of zero, then becomes valid only when a cross-region gate is enabled. A same-region gate is also tested to ensure it does not become a free shortcut. The refreshed 0.9.0 tests also verify that all optional travel helpers start disabled, the Jove marker uses `⌬`, the map help control is a viewport overlay rather than a layout item, and the first-route travel-mode reminder is shared/configurable across both planners.
