# PEARL 0.7.4 technical notes

## Why 0.7.4 exists

The 0.7.3 Windows diagnostic confirmed that the isolated Pathfinder `wryview` probe was not merely reporting a missing runtime: four retries terminated natively with Windows status `0xC0000005` (access violation) before the embedded browser could be created. PEARL itself remained open because the probe already ran in a disposable process.

0.7.4 therefore removes `wryview` completely. Pathfinder now uses `qtwebview2==0.5.0`, the stable pre-wry implementation based on Python.NET and Microsoft's native WebView2 control, with `pythonnet==3.1.0`. Qt WebEngine/Chromium remains excluded.

## Browser session and privacy boundary

- WebView2 receives `%LOCALAPPDATA%\PEARL-Pathfinder-WebView2\PathfinderProfile` as its user-data folder so the browser can retain the Pathfinder site's own session between PEARL launches.
- PEARL does not create, enumerate, read, copy, back up or export the contents of that browser profile.
- PEARL does not call cookie-manager or password-store APIs and does not put Pathfinder passwords, cookies, tokens or OAuth codes in `config.json`.
- Full login/callback URLs are not retained in PEARL state. Before browser navigation crosses into Qt state, user-info, query strings and URL fragments are stripped.
- The Pathfinder JavaScript integration executes only after the sanitized URL matches HTTPS `/map` on the configured Pathfinder origin. It reads map topology, active Pathfinder character ID and current location only.
- New-window/SSO requests are redirected into the same WebView2 control so authentication remains inside the same browser profile. The target URI is used transiently for navigation and is not logged or persisted by PEARL.

## Isolated native probe

The Pathfinder tab first starts a disposable child process using `about:blank` and a temporary browser profile. It records only safe stages (`import`, `construct`, `event-loop`, initialization result) plus the process return code. A crash cannot terminate the main PEARL process and the persistent Pathfinder profile is not touched by the probe.

## Windows runtime pin

The official 0.7.4 BAT workflow is pinned to Python 3.13 x64 with `py -3.13`. The 0.7.3 diagnostic ran under Python 3.14.6 and PySide6 6.11.1; Python 3.14 is not claimed as the sole cause of the access violation, but removing it from the supported build matrix reduces a native-runtime variable while the new backend is validated.

## Packaging

`PEARL.spec` includes `qtwebview2`, QtPy, Python.NET/CLR and relies on qtwebview2's PyInstaller data for the .NET WebView2 assemblies/native loader. A separate post-build audit requires those WebView2 files and rejects any accidental `wryview` payload. The existing audit still rejects Qt WebEngine/Chromium.

## Other regression fixed

The diagnostic also exposed a separate `NameError: LOGGER is not defined` in the automatic Ansiblex failure callback. `app.main_window` now defines its module logger before those error paths use it.

## Preserved behavior

The cyno travels independently by gates/Ansiblex to each required cyno waypoint, preserving the validated route semantics from the earlier jump-planner releases.

0.7.4 preserves all 0.7.2 planner/Lite Mode/Teamwork/highsec/wormhole features and the 0.7.3 security boundary. No authenticated PEARL ESI scope is added, removed or changed.

## Validation boundary

Automated/static validation can prove source consistency, privacy guards and packaging rules in the delivery environment. Actual WebView2 construction, EVE SSO and session persistence still require the Windows smoke test before 0.7.4 can be considered release-ready.
