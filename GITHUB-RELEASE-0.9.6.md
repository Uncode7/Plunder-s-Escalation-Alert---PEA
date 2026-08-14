## PEARL 0.9.6

Industrial Works usability and mining expansion.

### Production
- Moves item, character, inventory location and station/rig configuration into the detached **Item and station selection** window.
- Makes the manufacturing-character selector substantially wider and keeps long inventory locations readable.
- Refreshes Industrial Works assets, locations and industrial skills once when the workspace is entered.
- Renames the manual inventory refresh action to **Update assets**.
- Removes the repeated Station column from production rows. Station choice remains visible at the Manufacturing/Reaction category level.
- Makes production columns manually resizable and gives **Used by** full hover text.
- Combines blueprint ME/TE into one compact column. Double-click a manufacturing row to edit both values in a dedicated dialog.
- Adds reusable Sotiyo, Azbel, Raitaru, Tatara and Athanor station presets with useful T1 rig presets. Rig values remain editable for custom setups.

### Mining
- Mining now consumes the active Production chain and converts remaining asteroid-mineral, moon-material and ice requirements into raw mining targets.
- Reprocessing yield uses the selected station profile, security/rig modifiers, manual implant bonus and the selected character's ESI reprocessing/ore-processing skills.
- Raw ore/ice already present in the selected inventory location, or across all locations, is deducted before calculating how much remains to mine.
- Refined materials already present in inventory are already removed by the Production chain, so adding materials and refreshing assets reduces the mining target automatically.
- Production Resource Collection now focuses on gas, PI, exploration/salvage and other non-mining base inputs.

No authenticated ESI scope was added, removed or changed in 0.9.6.
