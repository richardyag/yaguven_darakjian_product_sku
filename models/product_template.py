# -*- coding: utf-8 -*-
from odoo import api, models

SEQUENCE_XMLID = "yaguven_darakjian_product_sku.seq_product_sku"
BRAND_ATTRIBUTE_NAME = "Brand"


class ProductTemplate(models.Model):
    """Assigns the Internal Reference right after creation, once the variant(s) exist
    and the template's Brand attribute value is known.

    Brand is not a field of its own - it is the existing "Brand" product.attribute,
    the same one the guided creation wizard (yaguven_darakjian_etiquetas) already asks
    for on most categories, right alongside Material, Purity, etc. Reusing it means
    the wizard needed no changes to feed this: whatever the person picks in that
    dropdown IS what drives the SKU, via the Short Code added onto the attribute value
    itself (see product_attribute_value.py), not a name lookup against a separate
    table - which would reopen the exact kind of duplicate-by-name mess (ALOR,
    Rebecca) found and merged on 2026-12-19.
    """

    _inherit = "product.template"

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
        if not brand_attribute:
            return
        for template in self:
            brand_line = template.attribute_line_ids.filtered(
                lambda l: l.attribute_id == brand_attribute
            )
            brand_value = brand_line.value_ids[:1]
            short_code = brand_value.short_code
            if not short_code:
                continue
            for variant in template.product_variant_ids:
                if variant.default_code:
                    continue
                variant.default_code = "%s.%s" % (short_code, sequence.next_by_id())
