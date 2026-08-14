# PEARL 0.9.5 Windows test checklist

## Inventory-aware production chain

- Select a T2 ship/component chain with several intermediate products.
- With no inventory selected, confirm the from-zero base resource list matches the expected chain.
- Put or select inventory containing only part of an intermediate component and refresh assets.
- Confirm **Owned** is consumed from that intermediate and only the missing quantity is expanded into child materials/runs.
- Supply the complete intermediate quantity and confirm its lower branch disappears from Resource collection.
- Mark an intermediate manually as **Acquired** and confirm the same branch pruning occurs immediately.
- Unmark it and confirm the branch returns.
- Change target quantity and confirm acquired marks remain isolated by production target.

## Station profiles

- Open Station profiles and create at least two profiles, e.g. Sotiyo Manufacturing and Tatara Reactions.
- Confirm structure presets populate their role bonuses.
- Enter manual rig and implant bonuses, save, reopen and confirm they persist.
- Select one profile for Manufacturing and another for Reactions.
- Confirm the Station column identifies the profile used by each construction category.
- Confirm changing a Manufacturing material bonus changes only manufacturing material demand, not reaction input formulas.

## TE / production time / skills

- Reconnect the manufacturing character once to grant `esi-skills.read_skills.v1`.
- Refresh ESI and confirm Industry / Advanced Industry / Reactions levels appear in the Production header.
- Confirm Manufacturing rows show ME, TE and effective Time.
- Double-click a Manufacturing TE value, change it and confirm time recalculates.
- Confirm Reaction rows use Reaction skill/facility reductions and do not expose editable manufacturing ME/TE behavior.

## Character, location and favorites

- Confirm Personagem/Character and Location controls are readable at normal Windows DPI.
- Select a long station/structure name and confirm substantially more of the name is visible than in 0.9.4.
- Favorite two inventory locations and confirm they sort to the top and retain the favorite marker after restart.
- Switch between All locations and one specific location and confirm the entire production shortage/tree recalculates from that stock.

## Acquired visual state

- Confirm rows with remaining shortage show `+` and do not use the completed highlight.
- Confirm a manually acquired or fully supplied row shows `✓` and receives the acquired highlight.
- Confirm partially supplied rows have their partial-stock highlight while still showing a remaining shortage.

## Regression smoke test

- Calculate one simple T1 item and one complex T2 item.
- Test all Resource collection / Construction copy buttons.
- Smoke-test Preview clicks/hotkeys/hotswap, A>B routing, suggested routes, Teamwork, map and Pathfinder.
