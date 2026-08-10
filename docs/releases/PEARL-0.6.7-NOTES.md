# PEARL 0.6.7 release notes

PEARL 0.6.7 refines the live map without changing the detached-map control layout.

## Map
- Universe is now a separate compact icon beside the region selector.
- Thera/Turnur connections pulse and rotate in regional and Universe views.
- Sovereignty is a normal map layer, with known blue alliance ownership highlighted separately.
- ADM data uses the current sovereignty data sources, is shown below systems and can be repositioned/resized through map calibration.
- Favorite locations open in their own dialog from `Favoritas ⭐`.

## Routing
- A > B gate routes can optionally use known Thera/Turnur connections.
- Routes containing a wormhole crossing are displayed on the map but are not sent as ESI waypoint chains, because ESI has no wormhole waypoint representation.

## Startup
- The splash remains visible for at least two seconds on a fresh launch. Reactivating an already-running tray instance stays immediate.

## ESI
- No new authenticated ESI scopes.
