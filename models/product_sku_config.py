# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

SEQUENCE_XMLID = "yaguven_darakjian_product_sku.seq_product_sku"


class YaguvenProductSkuConfig(models.Model):
    """One on/off switch per company for automatic SKU generation.

    Mirrors the shape of yaguven.commission.config in the commissions module: a
    settings record Janel/Gabriel can see and toggle, found and created on demand via
    `_get_for_company` rather than hand-seeded for every company.
    """

    _name = "yaguven.product.sku.config"
    _description = "Darakjian — Auto SKU Settings"
    _order = "company_id, id"

    name = fields.Char(
        required=True,
        default=lambda self: _("Auto SKU — %s", self.env.company.name),
    )
    company_id = fields.Many2one(
        "res.company",
        required=True,
        index=True,
        default=lambda self: self.env.company,
    )
    active = fields.Boolean(default=True)
    enabled = fields.Boolean(
        default=True,
        help="When on, every new product/variant without an Internal Reference gets "
             "one assigned automatically: its Brand's Short Code if it has one, or "
             "DRKJ otherwise. Never overwrites a reference entered by hand or by an "
             "import.",
    )
    next_sku_number = fields.Integer(
        string="Next SKU Number",
        compute="_compute_next_sku_number",
        inverse="_inverse_next_sku_number",
        help="The next number the Auto SKU sequence will use, regardless of brand — "
             "there is only one counter, shared by every Short Code. Recalibrate it "
             "here if it ever needs to change (e.g. the real highest number used in "
             "V16 moves before this goes live somewhere new); no need to go through "
             "Settings > Technical > Sequences for this one.",
    )

    def _get_sku_sequence(self):
        return self.env.ref(SEQUENCE_XMLID, raise_if_not_found=False)

    def _compute_next_sku_number(self):
        sequence = self._get_sku_sequence()
        for rec in self:
            rec.next_sku_number = sequence.number_next_actual if sequence else 0

    def _inverse_next_sku_number(self):
        sequence = self._get_sku_sequence()
        if not sequence:
            return
        for rec in self:
            sequence.write({"number_next": rec.next_sku_number})

    @api.constrains("company_id", "active")
    def _check_single_active_per_company(self):
        for rec in self:
            if not rec.active:
                continue
            others = self.search_count([
                ("company_id", "=", rec.company_id.id),
                ("active", "=", True),
                ("id", "!=", rec.id),
            ])
            if others:
                raise ValidationError(_(
                    "Active Auto SKU settings already exist for company \"%s\". "
                    "Archive the existing one before creating another."
                ) % rec.company_id.name)

    @api.model
    def _get_for_company(self, company):
        company = company or self.env.company
        config = self.search([
            ("company_id", "=", company.id),
            ("active", "=", True),
        ], limit=1)
        if not config:
            config = self.sudo().create({
                "name": _("Auto SKU — %s", company.name),
                "company_id": company.id,
            })
        return config

    @api.model
    def action_open_settings(self):
        """There is only ever one meaningful record per company (enforced by
        `_check_single_active_per_company`), so the menu should land straight on it,
        not on a list with a "New" button that would just trip that constraint."""
        config = self._get_for_company(self.env.company)
        return {
            "type": "ir.actions.act_window",
            "name": _("Auto SKU"),
            "res_model": "yaguven.product.sku.config",
            "view_mode": "form",
            "res_id": config.id,
            "target": "current",
        }
