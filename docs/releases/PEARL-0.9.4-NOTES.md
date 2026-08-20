# PEARL 0.9.4 — Industrial Works production workspace and inventory

Production now keeps item/BP selection in a separate modeless window so the main Industrial Works workspace can dedicate its height to Resource collection and Construction. Visible category tables reserve about eight rows, product/item columns are compact, and long `Used by` dependency lists are exposed through full tooltips.

Rows can be marked as acquired manually. A manufacturing character and asset location can also be selected to compare the generated plan against ESI personal assets. The inventory layer resolves nested items to their root location and reports Owned/Missing without changing the from-zero production quantities, Manufacturing/Reactions runs or ME calculations.

Authenticated ESI scope added: `esi-assets.read_assets.v1`. Existing characters need one reconnect to use inventory comparison.
