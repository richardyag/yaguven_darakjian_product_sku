# -*- coding: utf-8 -*-
from odoo import fields, models


class ProductBrand(models.Model):
    """Catalogue brand (e.g. "Shy Creation"), separate from the vendor/consignor
    contact it may or may not correspond to. The two usually ARE the same real
    business (confirmed live: most of Darakjian's existing "Brand" attribute
    values match a res.partner by name), but not always - some brands (Casio,
    Hublot) are not a direct consignment vendor, just a name stamped on the
    piece. Linking instead of merging keeps auto-SKU working for every brand,
    whether or not the matching vendor contact exists or is clean."""

    _name = "product.brand"
    _description = "Product Brand"
    _order = "name"

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    short_code = fields.Char(
        help='First segment of the auto-generated Internal Reference for products '
             'of this brand, e.g. "SHY" for Shy Creation -> "SHY.00012345". Leave '
             'empty to skip auto-generation for this brand.',
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Vendor / Consignor",
        help="The real-world contact this brand corresponds to, when it is also a "
             "vendor or consignor Darakjian buys from directly. Optional - leave "
             "empty for brands with no direct vendor relationship.",
    )

    _sql_constraints = [
        ("name_uniq", "unique(name)", "A brand with this name already exists."),
    ]
