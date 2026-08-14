# PEARL 0.9.4 Windows test checklist

## Industrial Works > Production layout

- Open Industrial Works > Production and confirm the main page is mostly dedicated to the result lists.
- Confirm each visible resource/construction category has enough height to display roughly 8 rows before its own scrolling is needed.
- Confirm the small **Select item** button opens the item/BP configuration in a separate modeless window.
- Confirm the selected item and target quantity remain visible beside the Select item button after the configuration window is closed.
- Confirm the compact Production tables do not force the entire Industrial Works page wider than before.
- Hover long **Used by** cells and confirm the tooltip contains the complete dependency list.
- Confirm the old explanatory paragraphs are no longer occupying the Production/Mining workspaces.

## Acquired state

- Mark a base resource as acquired and confirm its Missing amount becomes 0.
- Mark a construction item as acquired and confirm its Missing amount becomes 0.
- Restart PEARL and confirm acquired marks persist for the same root item/target quantity.
- Change the target quantity and confirm the acquired checklist is independent for the new production target.

## ESI inventory comparison

- Reconnect the intended manufacturing character once so the new `esi-assets.read_assets.v1` scope is granted.
- Select the manufacturing character in Production.
- Refresh character assets and confirm accessible asset locations populate the Location selector.
- Select **All locations** and confirm Owned/Missing use the aggregate character inventory.
- Select a specific station/structure/location and confirm Owned/Missing are recalculated only for that location.
- Put a material inside a ship/container and confirm it is still attributed to the root asset location rather than disappearing from the location total.
- Confirm the from-zero production quantities/runs themselves do not change when inventory is refreshed; inventory only reports Owned/Missing.

## Regression smoke test

- Calculate one T1 and one T2 production chain and confirm Resource collection / Construction still match 0.9.3 logic.
- Edit Manufacturing ME and confirm the chain recalculates.
- Test all production copy buttons.
- Smoke-test Preview clicks/hotkeys/hotswap, A>B routing, suggested routes, Teamwork, map and Pathfinder.
