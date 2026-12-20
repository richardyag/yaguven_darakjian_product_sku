# -*- coding: utf-8 -*-
from odoo import api, models

from .product_sku_config import SEQUENCE_XMLID

BRAND_ATTRIBUTE_NAME = "Brand"
DEFAULT_SHORT_CODE = "DRKJ"


class ProductProduct(models.Model):
    """Assigns the Internal Reference at the moment each VARIANT is created, not when
    the template is created - a variant born later (e.g. adding a Ring Size dimension
    to an existing single-variant product) needs one too, and the old template-level
    hook never saw it. Confirmed broken the other way on 2026-12-20 (Gabriel's test):
    the original variant lost its SKU when Odoo exploded it into several, and the new
    ones came out blank, because the hook only ran once, at product.template.create().

    Brand is not a field of its own - it is the existing "Brand" product.attribute,
    the same one the guided creation wizard (yaguven_darakjian_etiquetas) already asks
    for on most categories. The Short Code lives on the attribute VALUE itself (see
    product_attribute_value.py), read by id rather than by name - sidesteps the exact
    duplicate-by-name mess (two attribute values both named "ALOR", two both named
    "Rebecca") found and merged on 2026-12-19.
    """

    _inherit = "product.product"

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        config = self.env["yaguven.product.sku.config"]._get_for_company(self.env.company)
        if config.enabled:
            records._darakjian_assign_auto_sku()
        return records

    def _darakjian_assign_auto_sku(self):
        sequence = self.env.ref(SEQUENCE_XMLID, raise_if_not_found=False)
        if not sequence:
            return
        brand_attribute = self.env["product.attribute"].search(
            [("name", "=", BRAND_ATTRIBUTE_NAME)], limit=1
        )
        for variant in self:
            if variant.default_code:
                continue
            short_code = DEFAULT_SHORT_CODE
            if brand_attribute:
                brand_line = variant.product_tmpl_id.attribute_line_ids.filtered(
                    lambda l: l.attribute_id == brand_attribute
                )
                brand_value = brand_line.value_ids[:1]
                if brand_value.short_code:
                    short_code = brand_value.short_code
            variant.default_code = "%s.%s" % (short_code, sequence.next_by_id())
