# -*- coding: utf-8 -*-
{
    'name': 'Aged Receivable - Waste Management Filter',
    'version': '19.0.1.1.0',
    'category': 'Accounting/Reports',
    'summary': 'Waste Mngt checkbox on Accounting > Reporting > Aged Receivable',
    'description': """
Aged Receivable - Waste Management Filter
=========================================

Adds a "Waste Mngt" checkbox to the filter bar of the Aged Receivable report.

When it is ticked, the report only keeps the customer invoices (and credit
notes) that were booked on the "Waste Management" income account (code
400117, Chart of Accounts), plus the contacts' opening balances posted on
"Debtors Control Account Waste Management" (code 110001). The report keeps
its normal layout: one row per customer, unfoldable to the invoices, with
the same ageing columns, totals, PDF and XLSX exports. When it is not
ticked, the report is unchanged.
""",
    'author': 'Mobipine',
    'website': 'https://www.mobipine.com',
    'license': 'LGPL-3',
    'depends': ['account_reports_community'],
    'data': [],
    'assets': {
        'web.assets_backend': [
            'mp_aged_receivable_waste/static/src/**/*',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
