# PEARL 0.9.6 — test report

Validation performed against the clean 0.9.6 source candidate.

- Automated suite available in this environment: **633 passed**.
- Focused 0.9.1/0.9.4/0.9.5/0.9.6 Industrial Works set: **37 passed**.
- `python -m compileall`: passed.
- Translation catalogs: **1435 keys in each of 8 languages**.
- Full i18n audit: passed, including no direct UI literal violations and no unexpected English fallbacks.
- Source-path audit: passed.
- Qt symbol import audit: passed.
- Pathfinder privacy audit: passed.

`tests/test_esi.py` and `tests/test_history.py` are not collected in this Linux validation environment because PySide6 is unavailable here. The Windows executable still requires the normal smoke test before public release.

No authenticated ESI scope changed in 0.9.6. The Mining calculator reuses `esi-assets.read_assets.v1` and `esi-skills.read_skills.v1`.
