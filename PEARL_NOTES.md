# PEARL 0.9.8 Industrial Works contract

Production and Mining share one production plan and one selected ESI inventory snapshot. Final item/quantity edits are only applied when **Calculate chain** is pressed. Heavy Production/Mining calculations stay off the GUI thread. Background ESI/asset refresh is silent and must not show/hide progress widgets or move the layout; visible progress is reserved for explicit user actions.

Mining only auto-selects predictable normal sources. Border/A0 ores (Ducinium, Eifyrium, Mordunium, Ytirium) and Spodumain remain available as reference/SDE data but are never chosen automatically. Prismaticite and Unrefined Mineral mechanics remain excluded. Space filters prefer normal sources and use the Where to obtain view for outside-space alternatives; null-sec Tritanium can explicitly mention ratting-loot reprocessing as a practical alternative.

Raw ore/ice estimates use the selected reprocessing station profile, rig/security modifiers, manual reprocessing implant, ESI Reprocessing + Reprocessing Efficiency and the current grouped ore/moon/ice processing skill for each family. The grade selector uses non-compressed variants and the selected grade name is shown directly in the Mining table.

Gas is a first-class collection resource. Raw gas already owned is handled by the Production inventory-aware chain; compressed gas stock is additionally converted with the selected refinery's gas decompression bonus plus the character's ESI Gas Decompression Efficiency. Fullerites are treated as wormhole gas; Mykoserocin as k-space gas; Cytoserocin as low/null-oriented gas for the broad space filter.

Copy actions use tab-separated Item/Quantity as the first two fields with raw integer quantities and no translated section headers, making the clipboard usable in Excel and EVE Multi-Buy. Construction copies may contain additional tab-separated production columns after the first two fields.

Station profiles/favorites remain persistent per location. Known Upwell structure types may be detected from ESI structure type data, while rigs remain user-configured.

Authenticated ESI scopes in 0.9.8: 12. No scope changed in this release.

## Preserved route contract
The cyno travels independently by gates/Ansiblex while the conduit/Black Ops route remains a separate output.
