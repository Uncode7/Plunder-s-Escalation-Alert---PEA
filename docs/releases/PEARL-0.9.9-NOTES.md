# PEARL 0.9.9 — Industrial Works production/mining milestone

PEARL 0.9.9 consolidates the 0.9.x Industrial Works development into a usable Production and Mining workflow.

Production can recursively expand Manufacturing and Reactions to base resources, account for fixed runs, ME/TE, station profiles, rigs, skills, implants and existing inventory. Owned or manually acquired intermediates cut their lower branches so the remaining chain represents only what still needs to be produced.

Resource Collection is the shared base-material deficit list. Mining consumes that same deficit to estimate asteroid ore, moon ore, ice and gas requirements using reprocessing yield, existing stock and selected space/region constraints. Rare/special mechanics such as Prismaticite/Unrefined and Border/A0 ores are not used as normal automatic sources.

Industrial Works calculations run in background workers, automatic ESI refreshes remain silent, dropdowns are protected from accidental mouse-wheel changes, and clipboard output is compatible with Excel and EVE Multi-Buy. Background Jita 4-4 estimates provide a lightweight base-cost / sale-value reference.

The GitHub Release body can customize the in-app update popup through a `### Update highlights` section followed by bullet points. PEARL displays up to six of those bullets in the update notice.

No authenticated ESI scope was added, removed or changed in 0.9.9 itself.
