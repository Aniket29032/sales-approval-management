from odoo import fields, models, _
from odoo.exceptions import UserError
from markupsafe import Markup


class SaleRejectWizard(models.TransientModel):
    _name = "sale.reject.wizard"
    _description = "Reject Sale Quotation"

    sale_order_id = fields.Many2one(
        "sale.order",
        required=True,
        readonly=True,
    )

    reject_reason = fields.Text(
        string="Reject Reason",
        required=True,
    )

    def action_reject(self):
        self.ensure_one()

        order = self.sale_order_id

    # Only Approval Manager can reject
        if not self.env.user.has_group(
            "sales_approval_management.group_sale_approval_manager"
        ):
            raise UserError(
                _("Only the Sales Approval Manager can reject quotations.")
            )

    # Quotation must be waiting for approval
        if order.approval_state != "waiting":
            raise UserError(
                _("Only quotations waiting for approval can be rejected.")
        )

    # Update quotation
        order.with_context(
            bypass_approval_lock=True
        ).write({
            "approval_state": "rejected",
            "reject_reason": self.reject_reason,
            "approved_by": False,
            "approved_date": False,
        })

    # ==========================================================
    # CREATE APPROVAL HISTORY
    # ==========================================================

        order._create_approval_history(
            action="rejected",
            approval_reason=order.approval_reason,
            reject_reason=self.reject_reason,
            note=_("Quotation rejected."),
        )   

    # ==========================================================
    # CHATTER MESSAGE
    # ==========================================================

        order.message_post(
            body=Markup("""
                <b>Quotation Rejected</b><br/><br/>

                <b>Rejected By:</b> {}<br/>
                <b>Reason:</b><br/>{}
            """.format(
                self.env.user.name,
                self.reject_reason,
            ))
        )

    # ==========================================================
    # COMPLETE APPROVAL ACTIVITY
    # ==========================================================

        order._mark_approval_activity_done()

    # ==========================================================
    # SEND REJECTED EMAIL
    # ==========================================================

        template = self.env.ref(
            "sales_approval_management.mail_template_sale_approval_rejected"
        )

        if order.user_id.partner_id.email:

            template.send_mail(
                order.id,
                force_send=True,
                email_values={
                    "email_to": order.user_id.partner_id.email,
                    "partner_ids": [],
                    "recipient_ids": [],
                },
            )

        return {
            "type": "ir.actions.act_window_close",
        }