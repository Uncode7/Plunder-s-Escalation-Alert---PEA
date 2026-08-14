## PEARL 0.9.7

Industrial Works Mining fixes and performance hardening.

### Mining
- Restricts mining targets to real asteroid ore, moon ore and ice families from the SDE. Reprocessable modules, mining charges and unrelated items can no longer appear as ores.
- Excludes Prismaticite and Unrefined Mineral products from the normal deterministic mining planner.
- Renames the resource columns to **Asteroid ore**, **Moon ore** and **Ice**.
- Adds High-sec, Low-sec, Null-sec, Wormhole and Pochven source filtering.
- Marks unavoidable out-of-region sources with a red warning and explains the incompatibility on hover.
- Adds **Where to obtain** recommendations for material requirements that are unavailable in the selected space, including alternate-source notes.
- Shows one base ore family in the main list. Double-click a family to compare/select non-compressed ore grades and recalculate the amount required from their different yields.

### Performance
- Target item/quantity edits no longer recalculate the complete production chain in real time. Use **Calculate chain** to apply them.
- Heavy Production and Mining calculations now run in background workers with percentage progress bars.
- Repeated state changes are coalesced and a second calculation cannot pile up while one is already running.

### Locations / station profiles
- Adds a dedicated favorites-only location shortcut beside the complete asset-location selector.
- Creates persistent per-structure industrial profiles from accessible ESI locations and automatically identifies known structure types when the structure type is available.
- Rigs remain manually selectable/editable and saved station information is retained for later reuse.

No authenticated ESI scope was added, removed or changed in 0.9.7.
