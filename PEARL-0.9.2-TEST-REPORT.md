# PEARL 0.9.2 test report

- `python -m compileall -q app tests`: PASS
- `PYTHONPATH=. pytest -q tests/test_pearl_091.py`: 7 passed
- `PYTHONPATH=. pytest -q --ignore=tests/test_esi.py --ignore=tests/test_history.py`: 598 passed
- Fuzzwork current directory layout verified on 2026-08-13: individual tables are under `/dump/latest/csv/` as plain `.csv` files.
- Downloader keeps automatic legacy fallbacks for `.csv.bz2`, `.csv.gz` and root `.csv` layouts.
- No authenticated ESI scope changed.
