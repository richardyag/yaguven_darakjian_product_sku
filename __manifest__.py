# -*- coding: utf-8 -*-
{
    "name": "Darakjian — Auto SKU",
    "summary": "Automatic Internal Reference (SKU) generation: brand code + a global sequence.",
    "description": """
Replicates, as a small native module, the SKU algorithm Darakjian already used in
Odoo 16 through a paid third-party app ("product_auto_sku" by Globalteckz) — reverse
engineered from its live configuration, not guessed — but driven by Brand instead of
Category, per Armen/Gabriel's decision on 2026-12-18: brand is meant to be the
dominant organizing dimension going forward, not category.

    {brand's Short Code}.{next number from one global 8-digit sequence}

e.g. "SHY.00085941" for a Shy Creation piece. No dependency on the old app or any
other third-party code.

Scope, deliberately kept to what Darakjian actually uses today (the vendor-code and
attribute-code segments the old app also supported are NOT reproduced here — they were
already turned off before this was built; easy to add later if ever needed):

* A new "Brand" model (name + Short Code, e.g. "Shy Creation" -> "SHY"), with an
  optional link to the matching vendor/consignor contact when one exists — the two
  are usually the same real business (confirmed live: most of Darakjian's existing
  "Brand" attribute values match a res.partner by name), but not always, so the link
  is optional rather than merging the two concepts.
* A "Brand" field on the product, replacing the Category Short Code this module used
  before 2026-12-18 (removed, not kept as a fallback — see decision above).
* One company-wide on/off switch (Inventory > Configuration > Auto SKU).
* A new product only gets an auto SKU if it does not already have one — never
  overwrites a manually entered or imported Internal Reference.
* A product with no Brand set (~45% of the catalog today) is simply skipped, no
  error — same behavior the category version had for an unconfigured category.

The sequence starts above the highest number found anywhere in the existing catalog at
build time, so it can never collide with an already-used code, migrated or not.
""",
    "author": "Yagüven C.G.",
    "website": "https://github.com/Darakjian/yaguven_darakjian_product_sku",
    "category": "Inventory/Inventory",
    "version": "19.0.2.0.0",
    "license": "LGPL-3",
    "depends": ["product"],
    "data": [
        "security/ir.model.access.csv",
        "data/product_sku_sequence_data.xml",
        "data/product_sku_config_data.xml",
        "views/product_brand_views.xml",
        "views/product_sku_config_views.xml",
        "views/menu.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
