# -*- coding: utf-8 -*-
from odoo import fields, models


class ProductAttributeValue(models.Model):
    """Adds a Short Code and an optional vendor/consignor link to attribute values.

    Built for the "Brand" attribute specifically (Shy Creation -> SHCR, Casio -> CASI,
    etc.), since brand and vendor/consignor usually are the same real business but not
    always (Casio, Hublot are not a direct consignment vendor, just a name on the
    piece) - confirmed live against the catalog on 2026-12-19. Generic on the model
    rather than scoped to one attribute_id, same as default_extra_price and the other
    fields already here: any attribute could use a short code later without a schema
    change, and the wizard that creates products (yaguven_darakjian_etiquetas) already
    treats Brand like any other attribute - no reason for this one to be different.
    """

    _inherit = "product.attribute.value"

    short_code = fields.Char(
        help='Drives the Auto SKU segment for this value, e.g. "SHCR" for Shy '
             'Creation -> "SHCR.00012345". Leave empty to skip auto-generation for '
             "products using this value.",
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Vendor / Consignor",
        help="The real-world contact this value corresponds to, when it is also a "
             "vendor or consignor Darakjian buys from directly. Optional.",
    )
