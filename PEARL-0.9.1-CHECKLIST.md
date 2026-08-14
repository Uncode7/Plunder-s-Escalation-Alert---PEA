# PEARL 0.9.1 Windows test checklist

## First-use industry data
- Open **Industrial Works > Production** with no previous `industry_sde` cache.
- Confirm the UI remains responsive while the SDE tables download/build in background.
- Confirm the item/category controls become available after the local cache is ready.
- Restart PEARL and confirm Production opens from the local cache without downloading again.
- Press **Atualizar dados SDE** and confirm a successful refresh keeps the catalog usable.

## Item selection
- Confirm the item selector is contained in the compact production-selection group and does not consume the full Production page.
- Browse several EVE market-group paths and confirm only buildable products for that group are listed.
- Search for an item using 2+ characters and confirm results are capped to a compact list rather than showing the complete EVE catalog.

## T1 chain
- Select a normal T1 cruiser such as **Caracal** and calculate quantity 1.
- Confirm the chain reaches the final mineral/base inputs without inventing extra PI/reaction stages.
- Increase target quantity and confirm required materials/runs update.

## T2/reaction chain
- Select a T2 cruiser such as **Cerberus** or **Ishtar**.
- Confirm the final hull, T2 construction components/reaction products and their upstream materials appear.
- Confirm PI inputs remain PI instead of expanding their planetary-production chain.
- Confirm raw moon/resource inputs remain leaf rows.
- Find an intermediate shared by more than one parent and confirm its demand is aggregated before run rounding.

## Blueprint ME and fixed runs
- Confirm the selected T2 product starts at ME 2 unless a saved override exists.
- Double-click an editable manufacturing ME cell, change it, and confirm the chain recalculates and remembers the value.
- Confirm reactions show ME 0 and cannot be edited.
- Test an item whose recipe produces multiple units per run and confirm **Runs**, **Produced** and **Surplus** correctly cover the requested amount without underproduction.

## Regression smoke test
- Confirm **Mining** still opens as the intentionally empty page.
- Switch between Industrial Works, Pathfinder, map and Preview.
- Recheck A→B and suggested route planning, thumbnail/hotkey/hotswap switching and detached map behavior.
