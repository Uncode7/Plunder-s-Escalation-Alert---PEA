# PEARL 0.8.8 technical notes

## 0.8.8 Preview switching regression

0.8.7 restored synchronous thumbnail activation, but click, direct/shared hotkeys and hotswap still converged on the modified `WindowsApi.activate_window()` introduced in 0.8.5. On the affected Windows setup all three switch paths stopped changing the foreground EVE client while DWM preview rendering, dragging and crop/layout behavior remained live. 0.8.8 restores the 0.8.4 foreground activation implementation exactly at that shared boundary and removes the 0.8.5 retry/target-thread activation path.


## 0.8.7 Preview click activation regression

The 0.8.5/0.8.6 Preview mouse path deferred the `activated` signal with `QTimer.singleShot(0, ...)`. On affected Windows systems this could move `SetForegroundWindow` outside the effective user-input context and the thumbnail click would be rejected. 0.8.7 emits activation synchronously from the left-button input event again, while retaining root-window normalization, `AttachThreadInput`, foreground verification, logging and the bounded retry.

## 0.8.6 receipt and guided-monitoring contract

EVE Mail color markup is restricted to the exact in-game palette values using AARRGGBB strings. Legacy 0.8.5 web colors are migrated to their EVE-safe equivalents. The receipt line's leading ISK value is the final transfer (`gross loot credit - deduction + reimbursement`), while `actual_profit_isk` is computed independently as `gross loot credit - archived investment share`. Reimbursement therefore settles who fronted the escalation purchase without changing the economic profit of the 10/10 run.

Untouched personal 0.8.5 receipt defaults are migrated to empty overrides. Empty subject/footer fields resolve to translated generic defaults at send time, so changing PEARL's language also changes the automatic default mail copy. Custom user text remains untouched.

The Market Monitoring Start action has a guided missing-configuration path. With no selected monitoring channel it opens the channel settings. After the guided settings window closes with a market channel selected, PEARL moves to Regions & Filters, opens the Regions sub-tab and waits for a valid target. Selecting a region (or otherwise saving a filter configuration that creates a valid matcher target) starts monitoring automatically.

## 0.8.5 Teamwork settlement and receipt contract

Historical runs remain individual accounting snapshots but are presented as expandable run groups. The default real-sale settlement still aggregates every unpaid run. A selected-run settlement is an explicit optional action and uses the same proportional credit model on only the selected unpaid run IDs. Reimbursement transfers are netted across the settlement source runs: a negative reimbursement balance is deducted from that member's gross payout, a positive balance is added, and the final payout vector remains equal to the entered net sale.

Deleting a run removes it from the working history. If that run belonged to an existing settlement, the complete affected settlement is invalidated and any surviving source runs are reopened as unpaid instead of retaining an allocation computed from a now-incomplete source set. Backups/monthly archives remain recoverable.

Automatic receipts are post-settlement side effects. The ledger is saved first; EVE Mail is attempted asynchronously afterward. Failure to resolve recipients, missing sender configuration, ESI failure or a busy background task reports a warning but does not roll back the settlement. Recipient name resolution may target characters, corporations or alliances through public ESI. Sending reuses the existing `esi-mail.send_mail.v1` scope. User-selected receipt colors are restricted to PEARL's EVE-safe palette.

## 0.8.5 Preview activation contract

Preview windows intentionally return `MA_NOACTIVATE` so clicking their chrome does not steal focus before PEARL chooses the target EVE client. Mouse activation is therefore queued to the next Qt event-loop turn, outside the native `WM_MOUSEACTIVATE` transaction. Windows activation restores/shows the root target, temporarily joins relevant input threads when necessary, raises the target and verifies the resulting foreground root. One bounded retry runs after 90 ms if the first attempt fails. `pearl.preview` logs the target, previous foreground, result and retry outcome so a future rare Windows focus refusal can be diagnosed.

## 0.8.5 map UX contract

Focus Active Client means focus the active solar system, not fit the complete region. The map preserves a useful close scale and centers the node. First-hop external boundary systems may show the destination region name only when that region differs from the current map region. Overlay markers such as Pharolux inherit the completed system tooltip so ADM, chat/Intel and other details remain reachable under the marker. Intel alert details are appended after a `* * * * *` separator at the bottom of the tooltip. Sovereignty remains opt-in by default.


## 0.8.3 Preview sharing contract

Preview character profiles remain the persistent owner of character-specific settings even while the EVE client is offline. Operational Sources/Hotswap lists use the current window inventory by default, so closing a client removes only its live row/display; it does not delete its profile. The optional offline-profile toggle exposes saved rows for maintenance without making them permanent list noise.

A direct hotkey is intentionally shareable. Only online clients participate in the active binding, and a shared key cycles through those clients according to hotswap order. Offline saved bindings do not enter the keyboard hook. Direct/shared targets take precedence over global next/previous bindings when the same key is explicitly assigned to a character.

Crop favorites and layouts use both exact source mappings and ordered reusable slots. Exact names restore personalized state. Different target characters receive the saved slots in order, which makes a crop/layout created for one account group portable to another group. Character identity/display names are never copied through a reusable layout. Existing schema-v2 profiles are upgraded to schema v3 without replaying the old schema-v1 visual migration.

## 0.8.2 translation contract

PEARL now treats translation completeness as a release invariant instead of relying on the historical English fallback behavior. All eight configured languages contain the same 1,209 keys and preserve the same Python formatting placeholders as English. The static audit also checks the full catalog, including keys reached dynamically, so an old label cannot remain silently English simply because it is not visible to an AST scan of `tr("literal_key")` calls.

EVE proper names and intentionally shared in-game vocabulary remain unchanged where translation would make the interface less recognizable. Other user-visible copy is localized. Direct widget prose, including f-string literals, is audited separately so new hard-coded text cannot bypass the catalog unnoticed.

## 0.8.2 source-path contract

The cleanup is intentionally conservative. Static zero-reference analysis is used as an inventory, not as permission to delete arbitrary methods. Twenty-four function/method definitions and one unused class were removed only when they had no runtime references and were not framework callbacks or compatibility surfaces. Qt event overrides, `BaseHTTPRequestHandler` overrides, public/tested helpers and older PEARL aliases are retained in an explicit allowlist with a reason. A future unclassified zero-reference definition makes the source-path audit fail.

The cleanup does not alter the 0.8.1 Teamwork/route contract, Pathfinder's browser-owned authentication boundary, ESI scope set, updater semantics, or persistent user data formats.

## 0.8.1 pooled Teamwork settlement

Archived Teamwork runs remain immutable accounting snapshots. Each run stores the per-member estimated loot credit, allocated investment and estimated profit generated by that run. The real loot sale, however, is treated as one physical pool: every **unsettled** run is aggregated by member, the single actual net sale is distributed in proportion to each member's combined estimated loot credit, and all runs included in that pool receive the same settlement ID.

The history UI therefore has two intentionally different levels: the upper table is the audit trail (run × member credit), while the lower table is the current amount owed (one aggregate row per member across every unpaid run). Selecting a historical row is informational only and cannot create a partial settlement batch. Once the pooled sale is settled, those run/member credit rows remain available for audit but are excluded from the next unpaid pool.

## 0.8.1 route-cost and current-stop contract

A route target at the current origin is a real escalation stop with zero travel cost. The optimized target order retains it as the first stop. Sequential display carries that zero-travel stop as `current_start_target` while the ESI payload begins at the next travelled edge, avoiding a useless waypoint back to the system where the pilots already are.

Gate/cyno-support routing now compares equal-length alternatives by shortcut use after total travel steps. A normal gate edge costs no shortcut tiebreak, while Ansiblex and wormhole edges do. Pharolux support is similarly accepted only when the bridge-assisted candidate has strictly fewer travel steps than the normal gate/Ansiblex route. This keeps special infrastructure available when it saves time while avoiding fuel, bridge use or timer impact on ties.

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
