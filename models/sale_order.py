from markupsafe import Markup
from datetime import date

from odoo import fields, models, _
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    approval_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("waiting", "Waiting Approval"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
        ],
        string="Approval Status",
        default="draft",
        tracking=True,
        copy=False,
    )

    approval_reason = fields.Char(
        string="Approval Required For",
        readonly=True,
        tracking=True,
        copy=False,
    )

    reject_reason = fields.Text(
        string="Reject Reason",
        readonly=True,
        tracking=True,
        copy=False,
    )

    submitted_by = fields.Many2one(
        "res.users",
        string="Submitted By",
        readonly=True,
        copy=False,
    )

    submitted_date = fields.Datetime(
        string="Submitted On",
        readonly=True,
        copy=False,
    )

    approved_by = fields.Many2one(
        "res.users",
        string="Approved By",
        readonly=True,
        copy=False,
    )

    approved_date = fields.Datetime(
        string="Approved On",
        readonly=True,
        copy=False,
    )

    approval_history_ids = fields.One2many(
        "sale.approval.history",
        "sale_order_id",
        string="Approval History",
    )

    approval_history_count = fields.Integer(
        string="Approval History Count",
        compute="_compute_approval_history_count",
    )

    approval_history_ids = fields.One2many(
    "sale.approval.history",
    "sale_order_id",
    string="Approval History",
    )

    # ==========================================================
# APPROVAL HISTORY COUNT
# ==========================================================

    def _compute_approval_history_count(self):
        for order in self:
            order.approval_history_count = len(order.approval_history_ids)

    def action_confirm(self):
        self.ensure_one()

    # Manager approval - skip approval validation
        if self.env.context.get("bypass_approval"):
            return super().action_confirm()

    # Already waiting
        if self.approval_state == "waiting":
            raise UserError(
                _("This quotation is already waiting for approval.")
            )

    # Already approved
        if self.approval_state == "approved":
            return super().action_confirm()

    # Check approval rules
        required, reason = self._check_approval_required()

    # No approval required
        if not required:
            return super().action_confirm()

    # Submit for approval
        self.with_context(
            bypass_approval_lock=True
        ).write({
            "approval_state": "waiting",
            "approval_reason": reason,
            "submitted_by": self.env.user.id,
            "submitted_date": fields.Datetime.now(),
            "approved_by": False,
            "approved_date": False,
            "reject_reason": False,
        })

    # ==========================================================
    # CREATE APPROVAL HISTORY
    # ==========================================================

        self._create_approval_history(
            action="submitted",
            approval_reason=reason,
            note=_("Quotation submitted for approval."),
        )

    # ==========================================================
    # CHATTER MESSAGE
    # ==========================================================

        self.message_post(
            body=Markup("""
                <b>Quotation Submitted for Approval</b><br/><br/>

                <b>Submitted By:</b> {}<br/>
                <b>Approval Required:</b> {}<br/>
                <b>Total Amount:</b> {:.2f}
            """.format(
                self.env.user.name,
                reason,
                self.amount_total,
            ))
        )

    # ==========================================================
    # CREATE APPROVAL ACTIVITY
    # ==========================================================

        self._create_approval_activity()

    # ==========================================================
    # SEND EMAIL TO APPROVAL MANAGER
    # ==========================================================

        manager_group = self.env.ref(
            "sales_approval_management.group_sale_approval_manager"
        )

        template = self.env.ref(
            "sales_approval_management.mail_template_sale_approval_request"
        )

        for manager in manager_group.user_ids:

            if manager.partner_id.email:

                template.send_mail(
                    self.id,
                    force_send=True,
                    email_values={
                        "email_to": manager.partner_id.email,
                        "partner_ids": [],
                        "recipient_ids": [],
                    },
                )

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Approval Required"),
                "message": _(
                    "Quotation has been submitted for approval."
                ),
                "type": "warning",
                "sticky": False,
            },
        }
    # ==========================================================
# APPROVE
# ==========================================================

    def action_approve(self):
        self.ensure_one()

        if not self.env.user.has_group(
            "sales_approval_management.group_sale_approval_manager"
        ):
            raise UserError(
                _("Only the Sales Approval Manager can approve quotations.")
            )

        if self.approval_state != "waiting":
            raise UserError(
                _("Only quotations waiting for approval can be approved.")
            )

        self.with_context(
            bypass_approval_lock=True
        ).write({
            "approval_state": "approved",
            "approved_by": self.env.user.id,
            "approved_date": fields.Datetime.now(),
        })

    # ==========================================================
    # CREATE APPROVAL HISTORY
    # ==========================================================

        self._create_approval_history(
            action="approved",
            approval_reason=self.approval_reason,
            note=_("Quotation approved."),
        )

    # ==========================================================
    # CHATTER MESSAGE
    # ==========================================================

        self.message_post(
            body=Markup("""
            <b>Quotation Approved</b><br/><br/>

            <b>Approved By:</b> {}<br/>
            <b>Approval Date:</b> {}
            """.format(
            self.env.user.name,
            fields.Datetime.now(),
            ))
        )

    # ==========================================================
    # COMPLETE APPROVAL ACTIVITY
    # ==========================================================

        self._mark_approval_activity_done()

    # ==========================================================
    # SEND APPROVED EMAIL
    # ==========================================================

        template = self.env.ref(
            "sales_approval_management.mail_template_sale_approval_approved"
        )

        if self.user_id.partner_id.email:

            template.send_mail(
            self.id,
            force_send=True,
            email_values={
                "email_to": self.user_id.partner_id.email,
                "partner_ids": [],
                "recipient_ids": [],
            },
        )

    # ==========================================================
    # CONFIRM QUOTATION
    # ==========================================================

        return self.with_context(
            bypass_approval=True,
            bypass_approval_lock=True,
        ).action_confirm()
    # ==========================================================
    # REJECT
    # ==========================================================

    def action_open_reject_wizard(self):
        self.ensure_one()

        if not self.env.user.has_group(
            "sales_approval_management.group_sale_approval_manager"
        ):
            raise UserError(
                _("Only the Sales Approval Manager can reject quotations.")
            )

        if self.approval_state != "waiting":
            raise UserError(
                _("Only quotations waiting for approval can be rejected.")
            )

        return {
            "name": _("Reject Quotation"),
            "type": "ir.actions.act_window",
            "res_model": "sale.reject.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_sale_order_id": self.id,
            },
        }


    # ==========================================================
# CREATE APPROVAL HISTORY
# ==========================================================

    def _create_approval_history(
        self,
        action,
        approval_reason=False,
        reject_reason=False,
        note=False,
    ):
        self.ensure_one()

        self.env["sale.approval.history"].sudo().create({
            "sale_order_id": self.id,
            "action": action,
            "action_by": self.env.user.id,
            "action_date": fields.Datetime.now(),
            "approval_reason": approval_reason,
            "reject_reason": reject_reason,
            "note": note,
            "company_id": self.company_id.id,
        })

    # ==========================================================
# APPROVAL CHECK
# ==========================================================

    def _check_approval_required(self):
        self.ensure_one()

        config = self.env["ir.config_parameter"].sudo()

        enable_amount = config.get_param(
            "sales_approval_management.enable_amount_approval"
        )

        enable_discount = config.get_param(
            "sales_approval_management.enable_discount_approval"
        )

        approval_amount = float(
            config.get_param(
                "sales_approval_management.approval_amount",
                default=0,
            )
        )

        approval_discount = float(
            config.get_param(
                "sales_approval_management.approval_discount",
                default=0,
            )
        )

        amount_required = False
        discount_required = False

    # ==========================================================
    # AMOUNT APPROVAL
    # ==========================================================

        if enable_amount and self.amount_total >= approval_amount:
            amount_required = True

    # ==========================================================
    # DISCOUNT APPROVAL
    # ==========================================================

        if enable_discount:

            for line in self.order_line:

            # Ignore section and note lines
                if line.display_type:
                    continue

            # Check every product line discount
                if line.discount >= approval_discount:
                    discount_required = True
                    break

    # ==========================================================
    # APPROVAL RESULT
    # ==========================================================

        if amount_required and discount_required:
            return True, "Amount + Discount"

        if amount_required:
            return True, "Amount"

        if discount_required:
            return True, "Discount"

        return False, False
    # ==========================================================
    # LOCK RECORD
    # ==========================================================

    def write(self, vals):

    # Allow internal methods
        if self.env.context.get("bypass_approval_lock"):
            return super().write(vals)

        for order in self:

            if (
            order.approval_state in ("waiting", "approved")
            and not self.env.user.has_group(
                "sales_approval_management.group_sale_approval_manager"
            )
            ):
                state = dict(
                order._fields["approval_state"].selection
            ).get(order.approval_state)

                raise UserError(
                    _(
                        "You cannot modify this quotation because it is in '%s' status."
                    )
                    % state
                )

        return super().write(vals)


    # ==========================================================
# RESET TO DRAFT
# ==========================================================
# ==========================================================
# RESET TO DRAFT
# ==========================================================

    def action_reset_to_draft(self):
        self.ensure_one()

        if not self.env.user.has_group(
            "sales_approval_management.group_sale_approval_manager"
        ):
            raise UserError(
                _("Only the Sales Approval Manager can reset quotations.")
            )

        if self.approval_state != "rejected":
            raise UserError(
                _("Only rejected quotations can be reset to draft.")
            )

        self.with_context(
            bypass_approval_lock=True
        ).write({
            "approval_state": "draft",
            "approval_reason": False,
            "reject_reason": False,
            "submitted_by": False,
            "submitted_date": False,
            "approved_by": False,
            "approved_date": False,
        })

    # ==========================================================
    # CREATE APPROVAL HISTORY
    # ==========================================================

        self._create_approval_history(
        action="reset",
        note=_("Quotation reset to draft."),
        )

        self.message_post(
        body=Markup("""
            <b>Quotation Reset To Draft</b><br/><br/>

            <b>Reset By:</b> {}
        """.format(
            self.env.user.name,
        ))
    )

        return True
# ==========================================================
# CREATE APPROVAL ACTIVITY
# ==========================================================

    def _create_approval_activity(self):
        self.ensure_one()

        manager_group = self.env.ref(
        "sales_approval_management.group_sale_approval_manager"
        )

        todo_activity = self.env.ref(
        "mail.mail_activity_data_todo"
        )

    # Remove previous approval activities
        self.activity_ids.filtered(
            lambda a: a.activity_type_id == todo_activity
        ).unlink()

        for manager in manager_group.user_ids:

            self.with_context(
                bypass_approval_lock=True
            ).activity_schedule(
                "mail.mail_activity_data_todo",
                user_id=manager.id,
                summary=_("Quotation Approval"),
                note=_(
                    """
        Quotation %s requires your approval.

        Customer: %s

        Approval Required: %s
                """
                ) % (
                    self.name,
                    self.partner_id.name,
                    self.approval_reason,
                ),
                date_deadline=date.today(),
            )

# ==========================================================
# MARK APPROVAL ACTIVITY DONE
# ==========================================================

    def _mark_approval_activity_done(self):
        self.ensure_one()

        todo_type = self.env.ref("mail.mail_activity_data_todo")

        activities = self.activity_ids.filtered(
            lambda a: a.activity_type_id == todo_type
        )

        activities.action_feedback(
            feedback=_("Quotation reviewed.")
        )