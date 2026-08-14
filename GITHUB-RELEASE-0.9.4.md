## PEARL 0.9.4

### Update highlights
- Industrial Works Production now dedicates most of the workspace to the production lists.
- Item/BP configuration moved to a compact Select item window.
- Added acquired checkmarks plus ESI inventory comparison by manufacturing character and asset location.

Industrial Works > Production has been reorganized around the production plan itself. Resource and Construction groups now reserve substantially more vertical space, the item/product columns are more compact, and hovering `Used by` always exposes the complete dependency list.

Item selection, quantity and blueprint configuration now live behind a small **Select item** button, leaving the main Production workspace free for the generated lists. Unnecessary explanatory text was removed.

Each production-plan item can be marked as acquired manually. PEARL can also read the selected manufacturing character's personal assets and show **Owned** and **Missing** quantities for all locations combined or for a chosen station/structure/location. Items stored inside ships or containers are attributed to their root asset location.

Inventory is informational in 0.9.4: it does not modify the from-zero production recipe or run calculations yet.

### ESI scope change

PEARL 0.9.4 adds `esi-assets.read_assets.v1` to read the selected manufacturing character's personal assets. Existing characters must be reconnected once before inventory comparison can be used.
