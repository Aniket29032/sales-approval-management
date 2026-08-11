{
    "name": "Sales Approval Management",
    "version": "19.0.1.0.0",
    "summary": "Sales Quotation Approval based on Amount and Discount",
    "description": """
Sales Approval Management

Features
--------
* Amount Approval
* Discount Approval
* Approval Workflow
* Reject Wizard
* Set to Draft
* Chatter Tracking
* Approval History
""",
    "category": "Sales",
    "author": "Aniket Bhadauria",
    "website": "",
    "license": "LGPL-3",
    "depends": [
        "sale_management",
        "mail",
    ],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",


        "views/res_config_settings_views.xml",
        "views/sale_order_views.xml",
        "views/sale_approval_history_views.xml",


        "views/sale_reject_wizard_views.xml",

        "data/mail_templates.xml",

    ],
    "application": True,
    "installable": True,
}