## PEARL 0.9.5

### Update highlights
- Production inventory now changes the actual manufacturing chain instead of only reporting Owned/Missing.
- Added station profiles with structure, rigs, implants and separate Manufacturing/Reaction facility selection.
- Added production-time calculations using blueprint TE and the selected character's industrial skills.

Industrial Works > Production now calculates what still needs to be built. If an intermediate item is already available at the selected asset location, or is marked **Acquired**, PEARL subtracts it before expanding the next level of the chain. Fully supplied intermediates cut their entire lower branch; partial stock reduces only the remaining branch.

Reusable station profiles can represent NPC stations, Raitaru, Azbel, Sotiyo, Athanor, Tatara or a custom facility. Profiles support manual rig bonuses, manual implant bonuses and reprocessing fields prepared for the upcoming Mining/Reprocessing workspace. Manufacturing and Reactions can use different facility profiles.

Production rows now include blueprint TE and effective job time. Manufacturing time uses Industry and Advanced Industry skill levels; Reaction time uses Reactions. Skill levels are read from the selected ESI character when authorized.

The manufacturing-character and inventory-location controls are wider, frequently used inventory locations can be favorited, and acquired/satisfied rows now receive visible status highlighting.

### ESI scope change

PEARL 0.9.5 adds `esi-skills.read_skills.v1`. Existing characters must reconnect once before automatic industrial skill bonuses can be loaded.
