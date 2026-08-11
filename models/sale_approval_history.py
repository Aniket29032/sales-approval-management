from odoo import fields, models


class SaleApprovalHistory(models.Model):
    _name = "sale.approval.history"
    _description = "Sale Approval History"
    _order = "action_date desc, id desc"

    sale_order_id = fields.Many2one(
        "sale.order",
        string="Quotation",
        required=True,
        ondelete="cascade",
    )

    action = fields.Selection(
        [
            ("submitted", "Submitted"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
            ("reset", "Reset to Draft"),
        ],
        string="Action",
        required=True,
    )

    action_by = fields.Many2one(
        "res.users",
        string="Action By",
        required=True,
        readonly=True,
    )

    action_date = fields.Datetime(
        string="Action Date",
        default=fields.Datetime.now,
        readonly=True,
    )

    approval_reason = fields.Char(
        string="Approval Required For",
        readonly=True,
    )

    reject_reason = fields.Text(
        string="Reject Reason",
        readonly=True,
    )

    note = fields.Text(
        string="Notes",
    )

    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        readonly=True,
    )