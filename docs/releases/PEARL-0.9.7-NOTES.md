# PEARL 0.9.7 - Mining source validation, region filtering and calculation performance

0.9.7 fixes the first Mining planner iteration after real Windows testing. Reprocessing candidates are now restricted to actual EVE Asteroid-category ore/ice families, so modules, mining charges and other reprocessable items can no longer appear as mining targets. Prismaticite and Unrefined Mineral products are intentionally excluded because they use the separate Erratic/Unrefined reaction mechanic rather than deterministic normal ore reprocessing.

Mining is organized by Asteroid ore, Moon ore and Ice. A selectable space class (High-sec, Low-sec, Null-sec, Wormhole and Pochven) prioritizes sources normally available in that environment. If a required material cannot be sourced normally there, the row is marked with a red warning and the new Where to obtain view suggests an alternate space/source. Special-site sources are distinguished from dependable normal sources.

The main mining tables show one base ore family instead of compressed/grade duplicates. Double-click an ore family to compare its non-compressed variants/grades, see the estimated quantity needed with the current reprocessing setup and select the grade used by the plan.

Industrial recalculation no longer runs synchronously for every quantity edit. The production chain is recalculated only when Calculate chain is pressed for target quantity/item changes, while inventory/acquired/profile updates are coalesced. Production and Mining heavy calculations run through background workers with visible percentage progress and concurrent-run protection.

Inventory locations now have a dedicated favorites-only shortcut in addition to the full location selector. Accessible structures can seed a persistent profile for that exact location and auto-detect known structure types such as Sotiyo, Azbel, Raitaru, Tatara and Athanor; rigs remain manual and the saved profile survives even when that structure is not currently in the asset snapshot.

No authenticated ESI scope changed in this release.
