# PEARL 0.7.2 release candidate notes

PEARL 0.7.2 continues from the functional Pathfinder integration in 0.7.0 and consumes/discards the non-starting 0.7.1 build number. 0.7.1 proved that the Chromium payload could be removed, but Windows validation reported splash-then-exit before MainWindow appeared. Without the Windows crash log the native root cause is not declared confirmed.

## Startup / Pathfinder

- Qt WebView/WebView2 remains the lightweight path, but PEARL no longer forces a backend environment variable.
- The first native QWebView construction is exercised in a disposable child process. A native abort cannot kill the real PEARL process.
- Failed probes are cached for six hours, successful probes for the current PEARL version.
- The Pathfinder widget does not construct QWebView during MainWindow creation; it creates the surface lazily when the tab is opened.
- If WebView2 is unavailable, PEARL remains open and Pathfinder shows its unavailable/external-browser fallback.

## Navigation and route state

- Calculated route presentation is cleared on startup by default. Route input/settings continue to persist.
- `keep routes on close` explicitly opts back into restoring route visuals/state.
- A > B can use currently known Pathfinder wormhole edges independently from Thera/Turnur shortcuts.
- Long route options are placed on separate rows and expose full labels through tooltips.
- Highsec targets are rejected for true capital profiles and Rorqual. Black Ops and the four Jump Freighters are allowed to enter by a final gate-only highsec tail. Their jump/cyno portion remains low/null only.
- Black Ops/Jump Freighters starting in highsec may still jump outward to an in-range low/null destination/cyno.

## UI / Lite Mode

- Teamwork FC moved into Escalation Planner: Market, Active Escalations, Teamwork FC, Regions & Filters.
- Global settings long options are one row each; update controls remain grouped on the final row.
- Thera/Turnur uses the Intel & Danger master volume.
- Lite Mode is persistent, stops PEARL animation/pulse timers and slows recurring ESI, map, wormhole, Pathfinder, Preview management and chatlog polling. DWM thumbnail frames themselves are supplied by the Windows compositor and PEARL does not expose a true DWM frame-rate limiter; Lite Mode reduces PEARL's own Preview polling/management overhead instead.
- Turning Lite Mode off restarts PEARL once to restore normal timers/visual state.

## ESI

No authenticated PEARL ESI scope was added, removed or changed. Pathfinder still authenticates separately through Pathfinder.
