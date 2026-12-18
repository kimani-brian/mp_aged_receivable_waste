# Aged Receivable - Waste Management Filter

Standalone Odoo 19 addon for `account_reports_community`.

Accounting > Reporting > Aged Receivable gets a **Waste Mngt** checkbox in the
filter bar. When it is ticked, the report only keeps:

* the customer invoices and credit notes booked on the *Waste Management*
  income account (Chart of Accounts, code `400117`), and
* the contacts' opening balances posted on *Debtors Control Account Waste
  Management* (Chart of Accounts, code `110001`).

Layout, ageing columns, unfolding, totals, PDF and XLSX are those of the
normal report. When the box is not ticked, nothing changes.

## How the filter works

A receivable line does not say which income it bills, so the report keeps the
receivable lines of the entries that also have a line on the Waste Management
account (`models/account_report.py`, `_get_waste_management_domain`). Hence:

* a customer with waste and other invoices only shows the waste ones,
* waste credit notes are netted against the waste invoices,
* payments that are not reconciled with an invoice are left out, because they
  do not belong to any income account.

Opening balances have no `400117` line: the receivable is posted directly on
`110001`, so any receivable line on `110001` is kept too, whether the contact
has waste invoices or only an opening balance.

The domain is added in `account.report._get_options_domain` for the Aged
Receivable report only, so the on-screen report, the unfolded invoices, the
journal items opened from a cell and the exports all follow it. Aged Payable
is not touched.

The accounts are matched by code. To use others (or several), edit
`WASTE_MANAGEMENT_ACCOUNT_CODES` and `WASTE_MANAGEMENT_OPENING_ACCOUNT_CODES` in
`models/account_report.py`. Account codes are per company: `400117` belongs to
BIOHAZARD WASTE SOLUTION EAST AFRICA LTD, the "Waste Management" account of
TUGI HYGIENE SOLUTIONS has code `400101`.

## Install

Apps > Update Apps List, then install "Aged Receivable - Waste Management
Filter", or:

```
odoo -d <database> -i mp_aged_receivable_waste --stop-after-init
```

To update an already installed copy (after changing the filter), use `-u`
instead of `-i`, then restart the Odoo service and reload the browser (the
checkbox is a JavaScript asset).

## Tests

```
odoo -d <test database> -i mp_aged_receivable_waste --test-tags /mp_aged_receivable_waste --stop-after-init
```
