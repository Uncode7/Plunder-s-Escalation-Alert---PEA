# PEARL 0.6.6 release notes

PEARL 0.6.6 expands the interactive map without changing the detached-map layout.

## Live map data

The main map now has an icon-only, single-select overlay strip for public ESI activity and sovereignty data. The current choices are NPC kills, ship jumps, player ship kills, pod kills, sovereignty, ADM and raidable Skyhooks. A shared scale slider controls the proportional white circles and keeps its value when the selected metric changes. Selecting the empty-circle icon disables the metric layer entirely.

PEARL uses ship jumps as the public traffic metric. Exact unique pilots in space per system are not exposed by public ESI, so the UI describes this limitation rather than fabricating a player count.

## Thera and Turnur

Public EVE-Scout connections are refreshed in the background and shown as animated hazard rings. Thera is black/yellow; Turnur is red/black. Hovering a marked system shows the hub, signature, status and remaining lifetime when published.

New connections can also enter the Intel feed and play a dedicated configurable WAV alert, defaulting to the siren. Alerts are deduplicated and are only emitted when the connection belongs to a region containing the saved location of at least one configured ESI character, whether that character is currently active or inactive in PEARL.

## Map colors and startup

Hostile Intel markers are now red with an orange edge; CLR remains yellow. Live-data circles remain white. The selector stays in the main application when the map is detached.

Normal launches now show a lightweight PEARL splash while MainWindow loads. The splash includes the requested English AI credit and a direct link to Slazanger's SMT repository. Minimized startup does not show the splash.

## Compatibility

The Python 3.14+ source-build recommendation and dependency checks from 0.6.5 remain unchanged. Prebuilt PEARL.exe users still do not need Python installed.
