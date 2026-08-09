# PEARL 0.7.6 technical notes

## Why 0.7.6 exists

The Windows 0.7.4 diagnostic changed the failure classification. The Python.NET/WebView2 probe no longer crashed and the application really ran under Python 3.13.15, but the disposable probe exited with code 22 at `PEARL_WEBVIEW_PROBE:initialization-timeout`. This proves the requirements were present and the main PEARL process was healthy; the isolated test itself did not observe WebView2 initialization before its deadline.

## Probe lifecycle correction

The 0.7.4 probe displayed `QtWebView2Widget` directly as a top-level window and relied on the library's visibility-triggered initialization path. 0.7.6 mirrors the qtwebview2 usage pattern more closely: it creates a parent `QWidget`, attaches a `QVBoxLayout`, creates the WebView as a child, adds it to the layout and shows the host. The WebView is created with `lazyload=False`, so initialization is queued explicitly rather than relying on `showEvent`.

On Windows the disposable child also calls `CoInitializeEx(..., COINIT_APARTMENTTHREADED)` before importing Python.NET/CLR. WebView2/WinForms is a UI component and the probe now establishes the expected STA apartment before any managed runtime can choose a different COM model. A COM apartment mismatch is reported as its own privacy-safe probe stage.

The fresh disposable profile is still separate from the Pathfinder profile and now gets up to 25 seconds to initialize. It still loads only `about:blank`.

## Build gating

`install_requirements.bat` now runs the real source WebView2 probe after dependency/import/privacy checks. `build_exe.bat` runs the source probe before PyInstaller and then executes `dist\PEARL.exe --pathfinder-webview-probe` after packaging. A failed probe stops the workflow, so an executable with a nonfunctional embedded Pathfinder backend is not presented as a successful build. `test_pathfinder_webview.bat` exposes the same source probe as a focused diagnostic.

## Browser session/privacy boundary

The persistent Pathfinder session remains browser-owned under `%LOCALAPPDATA%\PEARL-Pathfinder-WebView2\PathfinderProfile`. PEARL does not enumerate or copy the browser profile and does not call cookie/password APIs. The integration JavaScript remains restricted to the configured HTTPS Pathfinder `/map` origin, and OAuth query/fragment material is stripped before navigation state enters PEARL. The disposable probe never touches the persistent profile.


## Preserved route semantics

The cyno travels independently by gates/Ansiblex to each required cyno waypoint, preserving the validated route semantics from the earlier jump-planner releases.

## Validation boundary

Static and automated validation can verify source consistency, privacy guards, dependency pins and the intended WebView2 lifecycle. The actual native initialization result is deliberately delegated to the new Windows probe and must pass on the user's machine before the build is considered Pathfinder-capable.
