# PEARL 0.5.6 technical notes

PEARL 0.5.6 keeps `%LOCALAPPDATA%\PlunderPEARL` and requires no manual migration. Existing ESI characters, escalations, timers, route presets, Ansiblex links, Pharolux cache and Preview Tool profiles remain compatible.


## 0.5.6 cache-first map refresh

- ESI reauthorization merges authentication fields over the previously stored character record, preserving `current_system_name`, `current_system_id` and other PEARL metadata until a new location result arrives.
- Pharolux remains persisted in `pharolux_cache`; the shared `pharolux_global_cache` now also records `character_ids` that have confirmed access to each structure.
- The map can use that permission-aware global snapshot only as a fallback when the per-character cache is unavailable.
- Manual map refresh now triggers live character locations plus forced background structure refreshes.
- Automatic location polling runs every 10 seconds and visual updates stay coalesced through the 220 ms location UI buffer.
- Static structure refresh remains low-frequency and never clears the visible cached map while ESI is pending.

## 0.5.5 startup, sequential delivery and map clarity

- Route/map providers may run while `MainWindow._build_ui()` is still creating navigation controls. Profile, origin and cyno-character helpers therefore use configuration fallbacks until the related combo boxes exist.
- Suggested escalation routes retain the full calculated plan, while `_current_recommended_route_payload()` slices a current leg for sequential ESI delivery. The full-route checkbox changes visualization only.
- The conduit pilot's ESI location advances the sequential target. Both the primary and cyno characters receive the new leg only after arrival at the previous escalation.
- Pharolux support is rendered once through `cyno_steps`: BRIDGE is orange and faster, while the cyno's gate/Ansiblex travel remains purple/green. Route-aware Pharolux suggestions remain beacon markers and no longer add a second animated branch.
- Regional layouts no longer import every cached Pharolux system. Markers appear only when the selected region or configured external-depth expansion already contains the system.
- Active escalations can be completed from the map or table with a profit prompt; completed records remain in accounting but are excluded from map markers.
- Multiple manual system/timer pairs are accepted in one line. Prefixes shorter than three characters are ignored and ambiguous matches open a system chooser.
- Optional Ansiblex, hybrid gate and Pharolux helpers are reset once to disabled defaults, then persist normally.
- Background location results are coalesced by a single-shot 220 ms UI buffer. Map/location safety refreshes and the preview watchdog run every 30 seconds using coarse timers. Detached-map animation checks the reparented graphics view visibility instead of only the hidden controls widget.


## 0.5.4 route delivery, access scope and timers

- The map continues to retain the complete cyno support itinerary for planning and visualization. ESI waypoint delivery uses the jump ship's route for the cyno character, so only actual cyno opening points are sent to the EVE client.
- The map's all-Pharolux layer reads only the per-character cache for the route's selected cyno character. The global discovery cache remains available for background warming but is no longer used as the visible authorization list.
- Animated route items are rendered as two synchronized dashed graphics: a wider dark outline below and the colored route above. Both receive the same moving dash offset.
- Active escalation remaining-time cells store their escalation ID and react only to a double-click on the time column. A manually entered remaining duration sets `timer_basis` to `manual_remaining_time`, preventing migration code from rebuilding it from the offer timestamp.


## Route-state isolation and corrected cyno transport

- Clearing a route sets the explicit map route source to `cleared`, empties persisted character gate routes where applicable and redraws with no route payload. The 16 ms animation timer remains available for intel, market and Pharolux markers, but it cannot reconstruct a route by itself.
- Cached ESI gate routes are shown only when there is no planner route, no escalation route and the user has not explicitly cleared the route layer.
- A cyno ship cannot follow a normal jump-drive activation. It must reach the next cyno waypoint by gates/Ansiblex, or be physically present with a bridge-capable Black Ops/Titan and be bridged to an already discovered Pharolux in range.
- A Pharolux shortcut is evaluated independently for every jump leg. There is no global bridge-count ceiling. The selected candidate minimizes staging plus bridge plus the gate/Ansiblex tail to the actual cyno waypoint and is used only when it is no worse than ordinary travel.
- Black Ops hulls are bridge- and conduit-capable; carriers are conduit-capable but not bridge-capable; titans are bridge-capable but not conduit-capable; other capital profiles receive neither capability unless the hull data explicitly says otherwise.
- A → B and escalation planning store independent maximum Pharolux-to-waypoint travel distances from 0 to 20 steps.


## Context-menu input lock

- The map snapshots its transform and scroll positions before opening the right-click menu.
- Pan, zoom, the detached move anchor and resize anchor remain disabled while the popup exists.
- Closing or cancelling the popup starts a one-second input guard and repeatedly restores the snapshot, preventing transparent click-through events from starting a persistent `ScrollHandDrag`.
- The menu exposes a direct action for removing accumulated jump-range distances.

## Route form and floating timer

- Origin, Destination and Mode use compact translation keys and a measured fixed label column.
- The origin character combo keeps a larger minimum width for long ESI character names.
- `DetachedTimerWindow` is a frameless translucent overlay sharing the map's `DragAnchor` and `ResizeAnchor` implementation.
- Floating timer geometry, background opacity, always-on-top state and handle visibility persist in the PEARL configuration.
- Start/Pause and Stop operate on the same live `ActivityTimerWidget` state as the main Timers tab.

## Structure loading

- Cached Ansiblex and Pharolux rows remain available immediately during startup.
- Ansiblex discovery runs in a dedicated `QThread` instead of the shared navigation worker.
- Structure ESI refresh uses a two-hour freshness interval and prioritizes regions containing active ESI characters.
- Route calculation and send buttons are not disabled by background structure refresh.

## Alert cooldowns

- Intel notifications share a global minimum sound interval of 15 seconds.
- Market notifications use an independent 5-second minimum interval.
- Messages received during a cooldown are not replayed when the interval expires.
- The fleet-count trigger defaults to the active character's current region and supports a manual-region mode.

## Route delivery and Pharolux

- The primary jump ship and cyno support routes share one ESI send action.
- The cyno travels independently by gates/Ansiblex to each jump destination and lights the cyno before the jump ship moves. A bridge step exists only for an accessible Pharolux shortcut used by a bridge-capable Black Ops or Titan.
- A jump-drive route always requires the configured cyno character and sends both waypoint lists, even when hybrid/Pharolux options are disabled.
- `route_use_pharolux` and `escalation_use_pharolux` default to `False`.
- Enabling either option displays the Pharolux safety warning.
- Cached accessible beacons are exposed to the map independently of route suggestions.
- Empty discovery caches are retried instead of being treated as valid for two hours.
- The map layer uses cyan rings and animated cyan branches for compatible Pharolux alternatives, including the configured gate/Ansiblex follow-up to the original waypoint.

## Map and battle report

- Active routes use custom moving dash patterns and z-values above danger/gate overlays.
- The detached map has a wide move bar and uses native Windows move/resize operations with manual fallbacks.
- Removing all active escalations also resets committed and pending fuel bookkeeping.
- The battle report separates standings into Blue and Red panels.
- Each panel includes loss count, estimated ISK lost and clickable individual killmails.

## Validation boundary

The delivery environment uses Python 3.13 without a compatible PySide6 wheel or Windows/DWM runtime. Python compilation, static checks and 317 non-GUI tests passed. Two existing GUI/ESI test modules could not be collected because PySide6 is unavailable. A Windows smoke test remains required for actual Qt rendering, DWM previews, SSO, structure permissions and live ESI waypoint delivery.
