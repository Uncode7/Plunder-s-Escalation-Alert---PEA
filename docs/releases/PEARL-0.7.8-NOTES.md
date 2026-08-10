# PEARL 0.7.8 candidate notes

## Windows validation focus

1. Run `install_requirements.bat` with Python 3.13 x64.
2. Run `build_exe.bat`.
   - The PyInstaller TOC check is advisory for WebView2 payload paths.
   - The authoritative gate is the final frozen `PEARL.exe --pathfinder-webview-probe` stage check.
   - A valid build must finish the frozen probe with `frozen-lib:ok` and `dom-loaded`.
3. Open the packaged executable and confirm Pathfinder renders inside the PEARL tab.
4. Complete Pathfinder ESI login, close PEARL completely, reopen it and confirm the WebView2-owned session persists.
5. Test Pathfinder -> PEARL wormhole map integration after login.
6. Detach and reattach the PEARL map several times to confirm the 0.7.7 visibility fix remains stable.

## Pharolux access policy

PEARL no longer assumes every positively-standing/access-search-visible Pharolux is usable. Route candidates are limited to:

- structures owned by the active character's own corporation;
- structures owned by the active character's own alliance;
- structures owned by explicitly trusted alliance names, with `Brave Collective` trusted by default.

The owner corporation and alliance are resolved through public ESI endpoints. No additional authenticated ESI scope is required. Old broader Pharolux caches are invalidated once when 0.7.8 loads.

## Teamwork FC

- `Add / update 10/10s in current run` is append/update behavior, not reset behavior.
- Existing per-run buyer and participant assignments remain untouched when syncing again.
- New open escalations can be added later to the same run.
- Closed historical escalations that were never in the current run are not imported merely because the user syncs again.
- If a linked Teamwork escalation is completed or failed, its source escalation is excluded from suggested escalation-map routes immediately and a stale recommended route is invalidated.

## ESI scopes

Authenticated PEARL scopes remain unchanged at 10. The new Pharolux ownership checks use public character/corporation/name-resolution ESI endpoints only.
