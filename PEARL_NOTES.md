# PEARL 0.8.0 technical notes

## 0.8.0 integration contract

Active Escalations remains the persistent source record for escalation identity, timer and map presence. Teamwork entries carry `source_escalation_id` and synchronize run accounting back to that source immediately. A Teamwork completion therefore closes the Active escalation without requiring the Teamwork run itself to be archived. New Teamwork entries first reuse an unsynced open Active escalation in the same system when one exists, preventing duplicate source records.

The sequential escalation planner keeps `steps` as the primary route truth established in 0.7.9. `show_full_escalation_route` remains visual-only: ESI delivery requests a sequential slice. Automatic advancement waits until both selected route pilots are reported at the current target, then waits six seconds, rechecks the same state/signature and sends the next slice to both pilots. Manual sending changes `sequential_route_last_target`, which invalidates any older delayed automatic send and prevents flooding.

ADM uses the modern sovereignty systems response and reads `solar_systems[].claim.alliance.development`. The aggregate `activity_defense_multiplier` drives the ADM metric while `military_level`, `industrial_level` and `strategic_level` are retained for hover and the visible ADM label. Legacy sovereignty map/structure endpoints are queried only when the modern response is empty.

The Pathfinder authentication boundary is unchanged: WebView2 owns its persistent browser profile under LocalAppData; PEARL does not read/store cookies, passwords or Pathfinder OAuth tokens. The permanent notice was reduced to a help button only; the privacy model itself did not change.


## Route planner integrity (0.7.9)

The planner now treats the primary `steps` chain as the canonical Black Ops/jump-ship route. Redundant `black_ops_route`, `jump_route`, and `route_systems` lists are normalized from that chain before map rendering, UI display, persistence delivery, or ESI waypoint delivery. The cyno logistics chain remains separate and is normalized from `cyno_steps`.

The A→B Black Ops and cyno text widgets no longer share the same grid cell. The cyno ESI export also prefixes its logistics origin before passing jump-light destinations to the common sender, so the sender's origin removal cannot drop the first actual cyno waypoint. Single-jump routes therefore still deliver one cyno destination.

## Pathfinder / frozen build

The 0.7.7 Windows build proved that Pathfinder could open inside the packaged executable even though the intermediate PyInstaller TOC audit reported the WebView2 `lib/` paths as missing. The TOC representation is therefore not a reliable release gate for a one-file package.

0.7.8 keeps the explicit root `lib/` mirror required by `qtwebview2==0.5.0`, but changes the TOC check to advisory. The authoritative test is the frozen executable probe itself: `dist\\PEARL.exe --pathfinder-webview-probe`. It verifies the extracted `_MEIPASS\\lib` payload and renders local HTML through WebView2 until `dom-loaded`.

## Pharolux access policy

ESI structure search means a structure is visible/searchable to the character, not necessarily that the character can activate that Pharolux. PEARL 0.7.8 therefore resolves the owning corporation and its alliance through public ESI and allows only:

- the current character's own corporation;
- the current character's own alliance;
- explicitly trusted alliance names, with `Brave Collective` trusted by default.

The ownership lookup uses public ESI endpoints and does not add OAuth scopes. Existing Pharolux caches from the broader standing-based policy are invalidated once.

## Teamwork route state

Teamwork escalation synchronization is append/update. Existing payer and participant assignments are run-owned data and survive later syncs. Newly encountered historical closed entries are not imported into the current run.

A linked Teamwork escalation with status completed/failed is considered closed by the escalation route optimizer. The live recommended plan is invalidated when Teamwork route state changes so a completed escalation cannot remain in a stale suggested map route.

## Preserved hybrid-route semantics

The cyno travels independently by gates/Ansiblex while the jump-capable ship follows its jump profile. Combined route delivery and optional Pharolux support keep these roles separate; 0.7.9 preserves that established behavior.
