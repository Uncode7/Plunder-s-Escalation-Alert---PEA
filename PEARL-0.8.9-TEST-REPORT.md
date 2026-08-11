# PEARL 0.8.9 test report

- `python -m compileall -q app tests`: PASS
- Targeted 0.8.9 fuel / Teamwork / updater / source regression set: 28 PASS
- Full runnable pytest suite in this container, excluding the two PySide6-dependent collection modules: 573 PASS
- `tools/audit_i18n.py`: PASS, 8 languages / 1267 keys each / 0 direct UI literal violations
- `tools/audit_source_paths.py`: PASS
- `tools/check_pathfinder_privacy.py`: PASS
- `tools/check_qt_symbol_imports.py`: PASS

Covered regressions include Jump Freighter hull-skill fuel reduction, Rorqual exclusion, Teamwork completion-before-archive, update-highlight parsing, per-version update dismissal wiring, white CLR map state, recipient-field refresh protection, settled-history net payments, persistent receipt snapshots, Copy receipt behavior and suggested-route preservation/recalculation.

Environment limitation: `tests/test_esi.py` and `tests/test_history.py` cannot be collected in this Linux/container runtime because PySide6 is not installed. They remain part of the Windows smoke-test path.
