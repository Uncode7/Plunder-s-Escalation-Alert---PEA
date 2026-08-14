## PEARL 0.9.9

Industrial Works is now a functional production and mining planning workspace, with inventory-aware manufacturing chains, reprocessing planning and several routing/UI fixes accumulated throughout the 0.9.x development cycle.

### Update highlights
- Industrial Works now calculates complete Production and Mining chains from raw resources to the selected item.
- Existing assets and acquired intermediates reduce the remaining production and mining requirements automatically.
- Mining planning now uses deterministic asteroid, moon ore, ice and gas sources with space/region compatibility warnings.
- Station profiles support structures, rigs, skills, implants, ME/TE and reprocessing bonuses.
- Production lists can be copied directly to Excel or EVE Multi-Buy, with background Jita 4-4 cost and sale estimates.
- Industrial Works UI and heavy calculations were optimized to reduce freezes, accidental dropdown changes and refresh layout jumps.

### Industrial Works

- Added the Production planner with recursive Manufacturing and Reaction expansion down to base resources.
- Added fixed-run planning, required quantity, output per run, produced quantity, surplus, ME/TE and effective production time.
- Added inventory-aware planning: owned/acquired intermediate items prune their lower production branches, including partial stock.
- Added Resource Collection as the shared base-material deficit list for minerals, moon materials, ice products, gas, PI, exploration/salvage and other inputs.
- Added the Mining planner driven directly by the remaining Resource Collection deficits.
- Added asteroid, moon ore, ice and gas planning with reprocessing yield, stock use and remaining amount to mine.
- Added deterministic space filtering for High-sec, Low-sec, Null-sec, Wormholes and Pochven, with warnings and alternative-source guidance when required resources are not normally available in the selected space.
- Excluded Prismaticite/Unrefined mechanics and rare Border/A0 ores from normal automatic mining choices.
- Added ore-grade/variant selection without cluttering the main table with every compressed/graded variant.
- Added reusable station profiles with structure type, rigs, manual implants and ESI industrial/reprocessing skills.
- Manufacturing and Reactions can use different production locations/profiles.
- Added persistent storage locations, station-specific profiles and quick-access favorite locations.
- Added one-click acquired-item clearing per category.
- Added silent background ESI refreshes so automatic updates do not resize or jump the interface.
- Heavy chain calculations now run in background workers and target changes apply through the explicit Calculate chain action.

### Clipboard and market estimates

- Base-material and full-chain copy actions use `Item<TAB>Quantity`, compatible with Excel and EVE Multi-Buy.
- Added background Jita 4-4 estimates for base-input cost, missing-input cost, selected-item sale value and gross margin.
- Market estimates are intentionally lightweight and do not yet include manufacturing job fees, invention costs, taxes or hauling.

### Routing and map

- Added optional Regional Gates to A→B and suggested escalation routes.
- A→B and suggested-route origin characters remain independent.
- Manual-origin A→B routes can send cyno waypoints even when the traveling ship is not registered in PEARL.
- Added Jove Observatory/Unidentified Wormhole and ice markers to the map, plus the map legend overlay.

### UI and stability

- Industrial Works dropdowns ignore mouse-wheel selection changes, so scrolling the page cannot silently alter settings.
- Improved station, region/space and production-table sizing and made relevant table columns manually resizable.
- Reduced redundant Preview native window work while preserving the known-good client switching path.
- Suggested escalation routes remain stable across waypoint/fuel/Teamwork synchronization.

### ESI scopes

Industrial Works uses the previously added personal asset and skill scopes. No authenticated ESI scope was added, removed or changed in 0.9.9 itself.
