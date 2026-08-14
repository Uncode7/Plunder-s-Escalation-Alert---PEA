# PEARL 0.9.5 — inventory-aware production and facility profiles

Industrial Works Production now uses available inventory and manual Acquired marks as inputs to the recursive plan itself. An intermediate item that is already supplied no longer expands into materials below it; partial stock only expands the missing portion.

Reusable station profiles store structure type, manual rigs, manual implants and future reprocessing fields. Manufacturing and Reaction categories can select different profiles. Construction rows now expose TE and effective production time, with Industry / Advanced Industry / Reactions levels read from the selected ESI character.

The Production top bar gives more room to manufacturing character and inventory location selection, supports favorite asset locations, and visually distinguishes acquired, fully supplied and partially supplied rows.

Authenticated ESI scope added: `esi-skills.read_skills.v1`. Existing characters need one reconnect to load industrial skills.
