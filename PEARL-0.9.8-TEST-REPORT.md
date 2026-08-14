# PEARL 0.9.8 test report

- `python -m compileall`: PASS
- pytest excluding `test_esi.py` and `test_history.py` (PySide6 unavailable in this Linux environment): **652 passed**
- Targeted Industrial Works 0.9.6/0.9.7/0.9.8 tests: **27 passed**
- i18n audit: PASS, 8 languages, 1474 keys each
- source-path audit: PASS, 35 classified zero-reference definitions
- Qt symbol import audit: PASS
- Pathfinder privacy audit: PASS
- ESI scopes: unchanged, 12 authenticated scopes

Windows smoke testing is still required for actual Qt layout, clipboard behavior, ESI assets and live station/gas data.
