# PEARL 1.0.6 — Test Report

## Automated validation in the available Linux/Python 3.13 environment

- `python -m compileall app tests`: PASS
- pytest excluding the two modules that directly require the unavailable PySide6 runtime (`tests/test_esi.py`, `tests/test_history.py`): **711 passed, 1 skipped**
- Targeted 1.0.6 Preview/hotkey/activation tests plus affected legacy contracts: **44 passed**
- Intra-package import-contract audit: PASS — **78 Python modules checked**
- Qt-symbol import audit: PASS — **16 files checked**
- i18n audit: PASS — **1,504 keys in each of 8 languages**, 0 direct UI literal violations
- source-path audit: PASS — **36 zero-reference definitions, all classified**
- Pathfinder privacy audit: PASS
- `app/esi_settings.py` diff vs 1.0.5: byte-identical; **14 authenticated scopes**
- Static activation audit: no `user32.BringWindowToTop(` call in `app/preview_tool.py`; `SetFocus` is intentionally restored around the foreground transfer.

## New regression coverage

1. `RegisterHotKey`/`WM_HOTKEY` is the primary hotkey delivery path.
2. Low-level keyboard hook is used only for registration failures.
3. Hotkey registration refreshes when foreground context changes.
4. Activation uses root HWND, `SetForegroundWindow` + `SetFocus`, target+foreground thread fallback and immediate detach.
5. `BringWindowToTop` stays absent.
6. Shared/hotswap and global cycle produce distinct activation sources.
7. Shared hotkeys still consider only online clients and preserve cycle order.
8. ESI scope count/source remains unchanged.

## Environment boundary

This environment has no Windows desktop/DWM and no PySide6 runtime. The physical `RegisterHotKey` delivery, Windows foreground authorization, EVE client focus transfer and packaged executable therefore cannot be proven here. The Windows checklist is the final acceptance gate.
