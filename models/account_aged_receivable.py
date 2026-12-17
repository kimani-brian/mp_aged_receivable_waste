# -*- coding: utf-8 -*-
from odoo import models


class AccountAgedReceivableReportHandler(models.AbstractModel):
    _inherit = "account.aged.receivable.report.handler"

    def _custom_options_initializer(self, report, options, previous_options):
        super()._custom_options_initializer(report, options, previous_options=previous_options)
        options["waste_management"] = bool((previous_options or {}).get("waste_management"))
