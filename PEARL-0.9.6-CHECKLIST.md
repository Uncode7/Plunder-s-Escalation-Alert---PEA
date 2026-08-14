# PEARL 0.9.6 Windows test checklist

## Industrial Works entry / ESI
- [ ] Open Industrial Works and confirm one automatic assets/locations/skills refresh occurs.
- [ ] Confirm the manufacturing-character field is wide enough for long character names.
- [ ] Confirm long station/structure names remain readable in the inventory-location selector.
- [ ] Confirm **↻ Atualizar assets** refreshes the snapshot manually.

## Production
- [ ] Open **⚙ Seleção de item e estações** and confirm item, character, inventory, station profiles, rigs and implants are configured there.
- [ ] Confirm Manufacturing and Reactions station selectors use the available horizontal space.
- [ ] Confirm production tables have no repeated Station column.
- [ ] Resize table columns manually and confirm the widths remain usable during the session.
- [ ] Hover **Usado por** and confirm the full parent list appears.
- [ ] Confirm ME/ET appears as one value such as `10/20`.
- [ ] Double-click a Manufacturing ME/ET value, change ME and ET independently, save and confirm the plan recalculates.
- [ ] Open station profiles, select Sotiyo/Azbel/Raitaru/Tatara/Athanor and confirm compatible T1 rigs are available as presets.
- [ ] Select a rig preset and confirm its bonuses populate automatically but remain manually editable.

## Acquired / inventory pruning
- [ ] Mark an intermediate component or T1 hull as acquired and confirm its entire lower material branch disappears.
- [ ] Unmark it and confirm the lower branch returns.
- [ ] Test partial inventory and confirm only the missing intermediate quantity expands downstream.

## Mining
- [ ] Select a ship/item whose chain needs common minerals and open Mining.
- [ ] Confirm asteroid ore targets appear instead of refined minerals.
- [ ] Test a T2/reaction-heavy item and confirm Moon mining targets appear when raw moon materials are required.
- [ ] Test an ice-consuming chain and confirm Ice mining targets appear.
- [ ] Change the reprocessing station profile and confirm mining quantities/yield update.
- [ ] Put raw ore/ice in the selected inventory location, refresh assets and confirm **A minerar** decreases.
- [ ] Switch between one inventory location and all locations and confirm stock deductions change accordingly.
- [ ] Add/refine required materials to inventory, refresh assets and confirm the production requirement and mining target decrease.

## Regression smoke test
- [ ] Preview thumbnail click, hotkeys and hotswap still switch clients.
- [ ] A→B routes and suggested escalation routes still work.
- [ ] Map detach/reattach remains functional.
- [ ] Pathfinder opens normally.
