# PEARL 1.0.10 TEST

PEARL 1.0.10 is a test build based on the stable PEARL 1.0.9 release.

## Copied EVE Locations

The clipboard importer keeps the tolerant 1.0.9 parsing rules but replaces the proportional raw-text preview with a structured nine-column table: Label, Type, Jumps, Solar System, Constellation, Region, Date, Ping Expiry and Creator. Ping Expiry is display-only and remains ignored by escalation timing.

## Market offers outside monitored regions

Valid escalation offers from selected market chats are recorded on the map/history even when their systems are outside the user's monitored alert area. These offers receive the normal gold availability animation/marker and can be acquired from history. Their acquire button is gray. Sound, tray and regional alert status remain gated by monitored systems. Explicit ignored systems remain excluded.

## Multi-location offer layout

History row height now follows actual system/action/message content instead of being capped at 156 px, preventing long multi-location offers from being clipped while keeping normal offers compact.

## Environmental map overlays

- Incursions: public ESI `/incursions/` data, including state, influence, staging, constellation, faction and boss availability.
- Metaliminal Storms: current center reports from the public EVE-Scout Rescue tracker. PEARL projects strong/core effects to the center + one jump and weak/periphery effects to two/three jumps, with type-specific effect tooltips.
- Temporary upstream failures retain the last good environmental cache.

## Map help control

The `?` help control is now part of the fixed PEARL map toolbar, not the graphics viewport. It remains stationary during zoom/pan and is not reparented into the detached map.

## ESI

No authenticated ESI scope was added, removed or changed. Total remains 14.
