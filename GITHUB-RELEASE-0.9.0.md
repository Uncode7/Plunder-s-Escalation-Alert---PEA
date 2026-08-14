## PEARL 0.9.0

PEARL 0.9.0 adds regional-gate jump routing, clearer map navigation and the foundation for the upcoming industrial workspace.

### Update highlights
- Jump-drive/conduit routes can optionally use cross-region stargates as **Regional gates** shortcuts.
- Jove Observatory systems now use a compact `⌬` marker while ice keeps the existing `❄` marker.
- Added a small map-overlay `?` legend explaining route, Ansiblex, Thera/Turnur, Pathfinder and resource markers.
- Optional route helpers start disabled, with a one-time configurable reminder explaining where to enable travel modes.
- Added the new **Industrial Works** workspace with **Mining** and **Production** sub-tabs.

### Routing
- Added a separate **Regional gates** toggle to A→B jump routes and suggested escalation routes.
- Cross-region stargates do not consume the optional ordinary-gate budget.
- Same-region gates remain governed by the existing ordinary-gate allowance.
- Ansiblex, optional ordinary gates, Regional gates and Pharolux remain disabled by default in both planners.
- The first normal route can show a short travel-mode reminder with **Don't show again**. The preference is available directly below the existing silent hybrid-route warning in both route settings windows.

### Map
- Jove Observatory / Unidentified Wormhole-capable systems use `⌬` inside the solar-system sphere.
- Ice systems retain the small `❄` marker beside the system sphere.
- A fixed `?` overlay in the map's upper-right corner provides a hover legend without changing the map layout or detached-map sizing.
- The legend covers calculated/dashed routes, saved Ansiblex links, Thera and Turnur wormhole rings, Pathfinder connections, Jove Observatories and ice systems.
- Marker data remains bundled locally from SMT static datasets under the existing MIT attribution.

### Industrial Works
- Added a new main **Industrial Works** tab beside Pathfinder.
- Added empty **Mining** and **Production** pages as the foundation for the next industrial features.
- No mining-log or production automation is enabled yet.

No authenticated ESI scopes were added, removed or changed.
