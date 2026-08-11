# Sales Approval Management

A custom **Odoo 19** module that provides a quotation approval workflow based on configurable quotation amount and product discount percentages.

The module helps organizations control quotation confirmation by requiring approval from authorized Sales Approval Managers whenever configured approval conditions are met.

## Overview

Sales Approval Management extends the standard Odoo Sales quotation workflow with configurable approval rules.

Approval can be required based on:

- Quotation total amount
- Product line discount percentage

When a quotation requires approval, it moves to **Waiting Approval** status and cannot be confirmed until an authorized manager approves it.

The module also provides approval activities, email notifications, chatter updates, rejection handling, and approval history.

## Key Features

- Amount-based quotation approval
- Discount-based quotation approval
- Configurable approval thresholds
- Sales Approval Manager role
- Approval and rejection workflow
- Rejection reason support
- Approval activities
- Email notifications
- Approval history
- Chatter integration
- Reset rejected quotations to draft
- Role-based access control
- Combined amount and discount approval
- Approval status displayed on quotations

## Approval Workflow

The quotation follows this workflow:

    Draft
       ↓
    Waiting Approval
       ↓
    Approved
       ↓
    Confirmed

If the quotation is rejected:

    Waiting Approval
       ↓
    Rejected
       ↓
    Reset to Draft
       ↓
    Waiting Approval

## Approval Conditions

### Amount Approval

The administrator can configure an approval amount.

For example:

    Approval Amount = 10,000
    Quotation Total = 15,000

Since the quotation total is greater than or equal to the configured amount, manager approval is required.

### Discount Approval

The administrator can configure a discount approval percentage.

The module checks the discount percentage entered on individual quotation product lines.

For example:

    Approval Discount = 10%
    Product Discount = 15%

Since the product discount reaches or exceeds the configured threshold, manager approval is required.

The module checks all quotation lines and triggers discount approval if any product line meets the configured condition.

## Combined Approval

Amount and discount approval can be enabled independently or together.

For example:

    Approval Amount = 10,000
    Approval Discount = 10%

If a quotation has:

    Total Amount = 15,000
    Product Discount = 15%

both conditions are satisfied.

The approval reason will be:

    Amount + Discount

The possible approval reasons are:

- Amount
- Discount
- Amount + Discount

## Approval States

| State | Description |
|---|---|
| Draft | Quotation is being prepared. |
| Waiting Approval | Quotation requires manager approval. |
| Approved | Quotation has been approved by an authorized manager. |
| Rejected | Quotation has been rejected by an authorized manager. |

## User Roles

### Salesperson

Salespersons can:

- Create quotations
- Modify quotations
- Submit quotations for approval
- View approval status
- View approval information
- View approval history

Salespersons cannot approve or reject quotations.

### Sales Approval Manager

Sales Approval Managers can:

- Review quotations waiting for approval
- Approve quotations
- Reject quotations
- Provide rejection reasons
- Reset rejected quotations to draft
- View approval history

## Email Notifications

The module includes email notifications for the following events:

### Approval Request

Sent to the configured Sales Approval Managers when a quotation is submitted for approval.

### Quotation Approved

Sent to the responsible salesperson when the quotation is approved.

### Quotation Rejected

Sent to the responsible salesperson when the quotation is rejected.

Email recipients are dynamically determined from Odoo users and partners. No fixed or hardcoded email addresses are required.

## Approval Activities

When a quotation enters the **Waiting Approval** state, approval activities are created for the Sales Approval Managers.

The activity contains important quotation information such as:

- Quotation number
- Customer
- Approval reason
- Approval requirement

Once the quotation is approved or rejected, the related approval activities are marked as completed.

## Approval History

The module maintains a dedicated approval history for quotations.

The history provides an audit trail of important approval actions.

It can contain:

- Date and time
- Action
- User
- Approval reason
- Rejection reason
- Notes

Example:

| Date | Action | User |
|---|---|---|
| 2026-08-11 | Submitted | Salesperson |
| 2026-08-11 | Approved | Sales Approval Manager |

This allows users to track how a quotation moved through the approval workflow.

## Chatter Integration

Important approval actions are recorded in the quotation chatter.

Examples include:

- Quotation submitted for approval
- Quotation approved
- Quotation rejected
- Approval information
- Rejection reason

This provides additional visibility into the quotation approval process.

## Configuration

Go to:

    Sales → Configuration → Settings

Configure the following options:

- Enable Amount Approval
- Approval Amount
- Enable Discount Approval
- Approval Discount
- Approval Manager

The amount and discount approval rules can be enabled independently according to business requirements.

## Installation

### 1. Copy the Module

Place the module inside your custom Odoo addons directory:

    custom/addons/sales_approval_management

### 2. Restart Odoo

Restart the Odoo server after adding the module.

### 3. Update the Apps List

Open Odoo and update the Apps list.

### 4. Install the Module

Search for:

    Sales Approval Management

and install the module.

### Command Line Installation / Upgrade

The module can also be installed or upgraded using:

    python3.11 odoo-bin -c odoo.conf -d your_database -u sales_approval_management

## Dependencies

The module depends on standard Odoo modules:

- `sale_management`
- `mail`

## Technical Information

| Item | Details |
|---|---|
| Module Name | `sales_approval_management` |
| Odoo Version | 19.0 |
| Application | Sales |
| Framework | Odoo |
| Programming Language | Python |
| View Technology | XML |
| Database | PostgreSQL |
| License | LGPL-3 |

## Module Structure

    sales_approval_management/
    │
    ├── __init__.py
    ├── __manifest__.py
    │
    ├── models/
    │   ├── __init__.py
    │   ├── sale_order.py
    │   └── sale_approval_history.py
    │
    ├── wizard/
    │   ├── __init__.py
    │   └── sale_reject_wizard.py
    │
    ├── views/
    │   ├── sale_order_views.xml
    │   └── sale_approval_history_views.xml
    │
    ├── security/
    │   ├── security.xml
    │   └── ir.model.access.csv
    │
    ├── data/
    │   └── mail_template.xml
    │
    └── README.md

## Security

The module uses Odoo security groups and access control to restrict approval operations.

The **Sales Approval Manager** group is responsible for manager-level approval operations.

Salespersons can submit quotations for approval but cannot perform manager approval or rejection actions.

Access rights are also provided for the approval history model so that approval history records can be created and viewed as part of the workflow.

## Example Workflow

A salesperson creates a quotation:

    Quotation: S00045
    Customer: ABC Company
    Total: ₹25,000
    Product Discount: 15%

Configured approval rules:

    Approval Amount: ₹20,000
    Approval Discount: 10%

The quotation satisfies both conditions:

    ₹25,000 >= ₹20,000
    15% >= 10%

The quotation is therefore moved to:

    Waiting Approval

The Sales Approval Manager receives an approval activity and email notification.

The manager can then:

### Approve

The quotation becomes:

    Approved

The normal Odoo quotation confirmation process then continues.

### Reject

The quotation becomes:

    Rejected

The manager provides a rejection reason.

The salesperson can then review the reason, modify the quotation, reset it to draft, and submit it again for approval.

## Future Enhancements

Possible future improvements include:

- Multi-level approval workflows
- Multiple approval stages
- Approval dashboards
- Approval reports
- Approval deadlines
- Automated approval reminders
- Advanced approval conditions
- Approval history smart button
- Approval analytics

## Author

**Aniket Bhadauria**

GitHub:

https://github.com/Aniket29032

## Repository

https://github.com/Aniket29032/sales-approval-management

## License

This project is licensed under the **LGPL-3** license.
