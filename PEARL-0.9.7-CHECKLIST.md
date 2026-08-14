# PEARL 0.9.7 Windows test checklist

## Production calculation / responsiveness
- [ ] Change the final item quantity several times and confirm the tables do not recalculate until **Calcular cadeia** is pressed.
- [ ] Press **Calcular cadeia** and confirm a progress bar shows percentage while the UI remains responsive.
- [ ] While a calculation is active, confirm repeated clicks cannot start many simultaneous calculations.
- [ ] Mark/unmark an intermediate item as acquired and confirm the update is coalesced and its lower material branch is still pruned/restored correctly.

## Mining source correctness
- [ ] Confirm Mining Laser Efficiency Charge, strip miners, Ice Harvester modules and other modules/charges never appear as asteroid/moon/ice sources.
- [ ] Confirm Prismaticite and Unrefined Mineral products do not appear in the normal mining plan.
- [ ] Confirm the first columns read **Minério de asteroides**, **Minério de Lua** and **Gelo** in pt-BR.
- [ ] Confirm compressed ore names are not shown as separate choices in the main Mining tables.

## Region / space filtering
- [ ] Test High-sec, Low-sec, Null-sec, Wormhole and Pochven selections.
- [ ] Confirm normal sources from the selected space are preferred.
- [ ] When no normal compatible source exists, confirm the row receives a red `!` and hover explains why.
- [ ] Open **Onde obter** and confirm an alternate source/space is suggested for unresolved or out-of-space materials.
- [ ] Confirm existing refined material and raw ore inventory still reduces the amount left to mine.

## Ore variants
- [ ] Double-click an asteroid/moon/ice family and confirm a grade-selection table opens.
- [ ] Confirm compressed variants are excluded from this selector.
- [ ] Select a higher-yield grade and confirm the required raw quantity changes after recalculation.

## Locations / profiles
- [ ] Favorite two inventory locations and confirm they appear in the dedicated favorites-only shortcut.
- [ ] Select a favorite directly and confirm the main location selector follows it.
- [ ] Select an accessible Sotiyo/Azbel/Raitaru/Tatara/Athanor and confirm the persistent station profile uses the detected structure type when ESI provides it.
- [ ] Add manual rigs, switch away, return to the location and confirm the station-specific profile/rig choices persist.

## Regression smoke test
- [ ] Preview thumbnail click, hotkeys and hotswap still switch clients.
- [ ] A>B and suggested escalation routes still calculate/send normally.
- [ ] Teamwork settlement/history remains functional.
- [ ] Map detach/reattach and Pathfinder remain functional.
