# -*- coding: utf-8 -*-
from odoo import models

AGED_RECEIVABLE_HANDLER = "account.aged.receivable.report.handler"

# Chart of Accounts codes used by the Waste Management filter.
# 400117: "Waste Management" income account (invoices / credit notes).
# 110001: "Debtors Control Account Waste Management" (opening balances).
WASTE_MANAGEMENT_ACCOUNT_CODES = ("400117",)
WASTE_MANAGEMENT_OPENING_ACCOUNT_CODES = ("110001",)


class AccountReport(models.Model):
    _inherit = "account.report"

    def _get_options_domain(self, options, date_scope):
        domain = super()._get_options_domain(options, date_scope)
        if options.get("waste_management") and self._get_custom_handler_model() == AGED_RECEIVABLE_HANDLER:
            domain += self._get_waste_management_domain()
        return domain

    def _get_waste_management_domain(self):
        """Receivable lines belonging to Waste Management.

        A receivable line carries no trace of the income it bills, so invoice
        lines are matched through their entry: an invoice posted on 400117
        keeps its receivable line, a credit note on 400117 too, and payments
        (which never touch the income account) are left out.

        Opening balances have no 400117 line at all: the contact's receivable
        is posted directly on 110001 ("Debtors Control Account Waste
        Management"), so those lines are kept as well.
        """
        income_accounts = self.env["account.account"].search(
            [("code", "in", list(WASTE_MANAGEMENT_ACCOUNT_CODES))]
        )
        opening_accounts = self.env["account.account"].search(
            [("code", "in", list(WASTE_MANAGEMENT_OPENING_ACCOUNT_CODES))]
        )
        return [
            "|",
            ("account_id", "in", opening_accounts.ids),
            ("move_id.line_ids.account_id", "in", income_accounts.ids),
        ]
