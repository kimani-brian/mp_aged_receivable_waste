# -*- coding: utf-8 -*-
from odoo import models

AGED_RECEIVABLE_HANDLER = "account.aged.receivable.report.handler"

# Chart of Accounts code of the "Waste Management" income account.
WASTE_MANAGEMENT_ACCOUNT_CODES = ("400117",)


class AccountReport(models.Model):
    _inherit = "account.report"

    def _get_options_domain(self, options, date_scope):
        domain = super()._get_options_domain(options, date_scope)
        if options.get("waste_management") and self._get_custom_handler_model() == AGED_RECEIVABLE_HANDLER:
            domain += self._get_waste_management_domain()
        return domain

    def _get_waste_management_domain(self):
        """Receivable lines of the entries that have a line on the Waste Management account.

        A receivable line carries no trace of the income it bills, so it is
        matched through its entry: an invoice posted on 400117 keeps its
        receivable line, a credit note on 400117 too, and payments (which never
        touch the income account) are left out.
        """
        accounts = self.env["account.account"].search(
            [("code", "in", list(WASTE_MANAGEMENT_ACCOUNT_CODES))]
        )
        return [("move_id.line_ids.account_id", "in", accounts.ids)]
