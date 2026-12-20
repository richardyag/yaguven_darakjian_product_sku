# -*- coding: utf-8 -*-
{
    "name": "Darakjian — Auto SKU",
    "summary": "Automatic Internal Reference (SKU) generation: brand code + a global sequence.",
    "description": """
Replicates, as a small native module, the SKU algorithm Darakjian already used in
Odoo 16 through a paid third-party app ("product_auto_sku" by Globalteckz) — reverse
engineered from its live configuration, not guessed — but driven by the "Brand"
attribute instead of Category, per Armen/Gabriel's decision on 2026-12-18: brand is
meant to be the dominant organizing dimension going forward, not category.

    {Brand value's Short Code}.{next number from one global 8-digit sequence}

e.g. "SHCR.00085941" for a Shy Creation piece. No dependency on the old app or any
other third-party code.

Brand is NOT a new field — it is the existing "Brand" product.attribute (confirmed
live: already configured as one of the attributes asked per category in the guided
product-creation wizard, yaguven_darakjian_etiquetas, on 109 of 161 categories, right
alongside Material, Purity, etc.). This module only adds a Short Code (and an optional
vendor/consignor link) onto each attribute VALUE — e.g. "Shy Creation" -> "SHCR" —
since brand and vendor/consignor usually are the same real business but not always
(Casio, Hublot aren't a direct consignment vendor, just a name on the piece). Reusing
the existing attribute, by its value's id rather than by matching names against a
separate table, sidesteps the exact duplicate-by-name mess (two attribute values both
named "ALOR", two both named "Rebecca") found and merged on 2026-12-19.

Since Brand now drives the SKU, its line was also moved to the FIRST position (ahead
of Material, Purity, etc.) in all 109 categories that already had it configured — so
it's the first thing asked in the wizard, not an afterthought at the bottom.

Scope, deliberately kept to what Darakjian actually uses today (the vendor-code and
attribute-code segments the old app also supported are NOT reproduced here — they were
already turned off before this was built; easy to add later if ever needed):

* A "Short Code" (and optional "Vendor / Consignor") field added to attribute values,
  visible in Inventory > Configuration > Attributes > Brand.
* One company-wide on/off switch (Inventory > Configuration > Auto SKU).
* A new product/variant only gets an auto SKU if it does not already have one — never
  overwrites a manually entered or imported Internal Reference.
* A product with no Brand value chosen, or whose Brand value has no Short Code yet,
  gets "DRKJ" instead — every new piece gets a code, no silent gaps (decided
  2026-12-20, replacing this module's earlier "skip it" behavior).
* Assigned at the VARIANT, not the template: adding an attribute dimension later
  (e.g. Ring Size) to an existing single-variant product still gets each new variant
  its own code, instead of leaving them blank (found and fixed 2026-12-20).
* The sequence's "Next SKU Number" is editable right on the Auto SKU settings screen —
  no need to go through Settings > Technical > Sequences to recalibrate it.

The sequence starts above the highest number found anywhere in the existing catalog at
build time, so it can never collide with an already-used code, migrated or not.
""",
    "author": "Yagüven C.G.",
    "website": "https://github.com/Darakjian/yaguven_darakjian_product_sku",
    "category": "Inventory/Inventory",
    "version": "19.0.4.0.0",
    "license": "LGPL-3",
    "depends": ["product"],
    "data": [
        "security/ir.model.access.csv",
        "data/product_sku_sequence_data.xml",
        "data/product_sku_config_data.xml",
        "views/product_attribute_value_views.xml",
        "views/product_sku_config_views.xml",
        "views/menu.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
