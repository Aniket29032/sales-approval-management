from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    enable_amount_approval = fields.Boolean(
        string="Enable Amount Approval",
        config_parameter="sales_approval_management.enable_amount_approval",
    )

    approval_amount = fields.Float(
        string="Approval Amount",
        config_parameter="sales_approval_management.approval_amount",
    )

    enable_discount_approval = fields.Boolean(
        string="Enable Discount Approval",
        config_parameter="sales_approval_management.enable_discount_approval",
    )

    approval_discount = fields.Float(
        string="Maximum Discount (%)",
        config_parameter="sales_approval_management.approval_discount",
    )

    approval_manager_id = fields.Many2one(
        "res.users",
        string="Approval Manager",
        config_parameter="sales_approval_management.approval_manager_id",
    )