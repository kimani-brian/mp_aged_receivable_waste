# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestAgedReceivableWaste(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env["res.company"].create({"name": "Aged Waste Co"})
        cls.env = cls.env(
            context=dict(cls.env.context, allowed_company_ids=[cls.company.id])
        )
        cls.env.company.totals_below_sections = True

        def account(code, name, account_type):
            return cls.env["account.account"].create(
                {
                    "code": code,
                    "name": name,
                    "account_type": account_type,
                    "company_ids": [(6, 0, [cls.company.id])],
                }
            )

        cls.receivable = account("982200", "Aged Receivable", "asset_receivable")
        cls.opening_receivable = account(
            "110001", "Debtors Control Account Waste Management", "asset_receivable"
        )
        cls.waste = account("400117", "Waste Management", "income")
        cls.other_income = account("400100", "Sales category 1", "income")
        cls.bank = account("982600", "Aged Bank", "asset_current")
        cls.equity = account("999999", "Opening Balance", "equity")
        cls.journal = cls.env["account.journal"].create(
            {"name": "Aged General", "code": "AGW", "type": "general", "company_id": cls.company.id}
        )
        cls.alpha = cls.env["res.partner"].create({"name": "Alpha Clinic"})
        cls.beta = cls.env["res.partner"].create({"name": "Beta Hospital"})
        cls.gamma = cls.env["res.partner"].create({"name": "Gamma Dental"})
        cls.delta = cls.env["res.partner"].create({"name": "Delta Lab"})

        # Alpha: waste invoice only.
        cls._post("2025-02-10", [
            (cls.receivable, 1000.0, 0.0, cls.alpha),
            (cls.waste, 0.0, 1000.0, False),
        ])
        # Beta: other income only.
        cls._post("2025-03-10", [
            (cls.receivable, 500.0, 0.0, cls.beta),
            (cls.other_income, 0.0, 500.0, False),
        ])
        # Gamma: one waste invoice and one other invoice.
        cls._post("2025-03-12", [
            (cls.receivable, 300.0, 0.0, cls.gamma),
            (cls.waste, 0.0, 300.0, False),
        ])
        cls._post("2025-03-15", [
            (cls.receivable, 700.0, 0.0, cls.gamma),
            (cls.other_income, 0.0, 700.0, False),
        ])
        # Alpha waste credit note and an unallocated payment.
        cls._post("2025-03-20", [
            (cls.receivable, 0.0, 100.0, cls.alpha),
            (cls.waste, 100.0, 0.0, False),
        ])
        cls._post("2025-03-25", [
            (cls.bank, 50.0, 0.0, False),
            (cls.receivable, 0.0, 50.0, cls.beta),
        ])
        # Opening balances: Alpha already has waste invoices, Delta only has
        # its opening balance. Both live on the 110001 debtors control account.
        cls._post("2025-01-15", [
            (cls.opening_receivable, 150.0, 0.0, cls.alpha),
            (cls.equity, 0.0, 150.0, False),
        ])
        cls._post("2025-01-20", [
            (cls.opening_receivable, 400.0, 0.0, cls.delta),
            (cls.equity, 0.0, 400.0, False),
        ])

    @classmethod
    def _post(cls, date, lines):
        move = cls.env["account.move"].create(
            {
                "move_type": "entry",
                "company_id": cls.company.id,
                "journal_id": cls.journal.id,
                "date": date,
                "line_ids": [
                    (0, 0, {
                        "name": "Aged line",
                        "account_id": account.id,
                        "debit": debit,
                        "credit": credit,
                        "partner_id": partner.id if partner else False,
                    })
                    for account, debit, credit, partner in lines
                ],
            }
        )
        move.action_post()

    def _options(self, xmlid="aged_receivable", **extra):
        report = self.env.ref("account_reports_community.%s" % xmlid)
        previous = {
            "date": {
                "filter": "custom",
                "mode": "range",
                "date_from": "2025-04-30",
                "date_to": "2025-04-30",
            }
        }
        previous.update(extra)
        return report, report.get_options(previous)

    @staticmethod
    def _totals(lines):
        """{partner name: Total column} of the partner rows, plus the grand total."""
        return {
            line["name"]: line["columns"][-1]["no_format"]
            for line in lines
            if line.get("columns")
        }

    def test_option_is_off_by_default(self):
        report, options = self._options()
        self.assertIs(options["waste_management"], False)

    def test_aged_payable_has_no_option(self):
        report, options = self._options("aged_payable")
        self.assertNotIn("waste_management", options)

    def test_unchecked_report_is_unchanged(self):
        report, options = self._options()
        totals = self._totals(report.get_report_information(options)["lines"])
        self.assertEqual(totals["Alpha Clinic"], 1050.0)
        self.assertEqual(totals["Beta Hospital"], 450.0)
        self.assertEqual(totals["Gamma Dental"], 1000.0)
        self.assertEqual(totals["Delta Lab"], 400.0)
        self.assertEqual(totals["Total Aged Receivable"], 2900.0)

    def test_checked_keeps_waste_customers_only(self):
        report, options = self._options(waste_management=True)
        self.assertIs(options["waste_management"], True)
        lines = report.get_report_information(options)["lines"]
        totals = self._totals(lines)
        self.assertNotIn("Beta Hospital", totals)
        # Waste invoice net of the waste credit note, plus the opening balance.
        self.assertEqual(totals["Alpha Clinic"], 1050.0)
        # Only the waste invoice of Gamma, not the other 700.
        self.assertEqual(totals["Gamma Dental"], 300.0)
        # Delta has no waste invoice, only an opening balance on 110001.
        self.assertEqual(totals["Delta Lab"], 400.0)
        self.assertEqual(totals["Total Aged Receivable"], 1750.0)

    def test_checked_keeps_report_layout(self):
        report, options = self._options()
        _, waste_options = self._options(waste_management=True)
        labels = lambda opts: [c["expression_label"] for c in opts["columns"]]
        self.assertEqual(labels(options), labels(waste_options))
        names = [
            l["name"] for l in report.get_report_information(waste_options)["lines"]
            if not l["name"].startswith("Total ") or l["name"] == "Total Aged Receivable"
        ]
        self.assertEqual(
            names,
            [
                "Aged Receivable",
                "Alpha Clinic",
                "Delta Lab",
                "Gamma Dental",
                "Total Aged Receivable",
            ],
        )

    def test_unfolded_customer_only_shows_waste_invoices(self):
        report, options = self._options(waste_management=True)
        gamma_line = next(
            line for line in report.get_report_information(options)["lines"]
            if line["name"] == "Gamma Dental"
        )
        report, options = self._options(
            waste_management=True, unfolded_lines=[gamma_line["id"]]
        )
        lines = report.get_report_information(options)["lines"]
        invoice_totals = [
            sum(
                column["no_format"] or 0.0
                for column in line["columns"]
                if column["expression_label"].startswith("period")
            )
            for line in lines
            if line.get("level", 0) > gamma_line["level"]
            and line.get("columns")
            and not line["name"].startswith("Total ")
        ]
        self.assertEqual(invoice_totals, [300.0])

    def test_exports_follow_the_filter(self):
        report, options = self._options(waste_management=True)
        lines, _options = report._get_export_lines(options, raw_values=False)
        names = [line["name"] for line in lines]
        self.assertIn("Alpha Clinic", names)
        self.assertIn("Delta Lab", names)
        self.assertNotIn("Beta Hospital", names)
