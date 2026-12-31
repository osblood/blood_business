# Finance, Invoicing & Budgets

The **Money** workspace (`finance` domain) manages every commercial cash inflow and outflow — from issuing customer invoices and recording vendor bills to tracking departmental budgets, cost centers, P&L plan lines, and multi-scenario revenue projections.

## Invoicing Workflow

Open **Money** → **Invoices** to filter sales and purchase invoices by status (**Sent**, **Paid**, **Partially paid**, **Overdue**) or search by invoice number and company.

<!-- mdbooklet:image width="100%" align="center" caption="Money workspace in hbiz_ui (light theme) showing sales and purchase invoices with status filter pills, linked companies, total amounts, paid amounts, and issue dates." -->
![Finance and Invoicing](../img/05_money_invoices.png)

### From Draft to Paid

1. **Create a draft invoice (`invoice_save`):** Click **+ New invoice**, choose the customer or supplier company, set the invoice number and dates, and add one or more line items with description, quantity, unit price, and VAT/tax percentage.
2. **Send and book (`invoice_post`):** Posting a draft invoice locks its commercial lines and automatically creates the balanced double-entry journal entry in the company's accounting book (debiting accounts receivable and crediting revenue and VAT payable for sales invoices, or the reverse for purchase bills).
3. **Record payments (`invoice_payment_record`):** As bank transfers arrive, record full or partial payments with a bank reference. Blood Business updates `paid` and transitions the status between **Partially paid** and **Paid**.
4. **Cancel cleanly (`invoice_cancel`):** Canceling a posted invoice automatically posts a reversing entry in the ledger so the audit trail stays intact — nothing is silently erased.

<!-- mdbooklet:page-break -->

## Exact Micro-Unit Money Representation

Every monetary figure across Finance, Accounting, Sales, HR, and Capital uses exact integer arithmetic:

- Amounts are stored as `(currency, micro_units)` where `€1.00` = `1,000,000` micro-units.
- Sums, tax calculations, partial payments, and multi-line subtotals never suffer binary floating-point rounding bugs.
- Different currencies are always tracked and displayed separately — `EUR`, `USD`, and `GBP` balances are never blindly summed without an explicit exchange rate.

## Budgets, Cost Centers & Forecasting

Beyond invoicing, the remaining tabs in **Money** give founders and controllers forward-looking financial control:

| Tab | What You Manage | How It Connects |
|---|---|---|
| **Plan lines (`pnl_entry`)** | Monthly planned revenue and expense lines tagged by category, company, and cost center. | Feeds variance tracking and executive P&L planning. |
| **Budgets (`budget`)** | Planned spend limits per cost center and period (`period_start` to `period_end`). | Powers the **Budget** (Budget vs. Actual) report under Accounting. |
| **Cost centers (`cost_center`)** | Departmental budget codes with monthly targets and owners. | Links directly to HR departments, invoices, and plan lines. |
| **Products (`product`)** | Internal revenue catalog with SKU, billing cadence, category, and pricing. | Referenced by revenue projections and commercial quoting. |
| **Projections (`revenue_projection`)** | Monthly revenue forecasts grouped by scenario (base, upside, downside) and product. | Supports runway and fundraising scenario planning. |

<!-- mdbooklet:page-break -->
