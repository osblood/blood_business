# Double-Entry Accounting & Reports

The **Accounting** workspace (`accounting` domain) is a complete double-entry bookkeeping engine. It handles multi-book charts of accounts, balanced journal entries, partner sub-ledgers, bank statement imports, open-item matching, fixed-asset depreciation, VAT/tax returns, fiscal year locking and closing, and nine real-time financial reports.

## Real-Time Financial Reports

Clicking **Accounting** opens directly onto the **Reports** tab. Pick an accounting **Book** (for example, *Acme Robotics NV*) and a time span (**This month**, **This quarter**, **This year**, **Last year**, or **Everything**) to generate live figures directly from posted journal entries.

<!-- mdbooklet:image width="100%" align="center" caption="Accounting workspace in hbiz_ui (light theme) displaying the Profit and Loss report for Acme Robotics NV across the 2026 fiscal year, with one-click tabs for Balance sheet, By month, Cash flow, Runway, Open items, Budget, Trial balance, and Ledger." -->
![Accounting Profit and Loss Report](../img/06_accounting_reports.png)

### The Nine Built-In Reports

<!-- mdbooklet:avoid-break-start -->
| Report Tab | RPC Method | What It Shows |
|---|---|---|
| **Profit and loss** | `report_profit_loss` | Total revenue, total expense, net result, and account-by-account closing balances for the selected period. |
| **Balance sheet** | `report_balance_sheet` | Assets, liabilities, and equity snapshot as of the end date. |
| **By month** | `report_monthly` | Month-by-month revenue, cost, and net result table paired with an interactive multi-series line chart. |
| **Cash flow** | `report_cash_flow` | Cash inflows and outflows categorized by operating, investing, and financing movements. |
| **Runway** | `report_runway` | Current cash position, average burn rate, and remaining months of runway. |
| **Open items** | `report_open_items` | Unmatched receivable and payable items aged by partner and due date. |
| **Budget** | `report_budget_vs_actual` | Side-by-side comparison of planned cost-center budgets against actual posted ledger spend. |
| **Trial balance** | `report_trial_balance` | Every account's opening balance, period debits, period credits, and closing balance. |
| **Ledger** | `report_ledger` | Chronological line-by-line general ledger movements with journal and partner references. |
<!-- mdbooklet:avoid-break-end -->

## Core Bookkeeping Tabs & Workflows

### Setting Up a Book (`book_setup`)

Create a **Book** for each legal entity (specifying company, base currency, and accounting framework), then run **Set up accounts, journals and taxes** (`book_setup`) to seed a ready-to-use chart of accounts, sales/purchase/bank/general journals, and standard tax codes in one step.

### Journal Entries (`entry_save`, `entry_check`, `entry_post`, `entry_reverse`)

- Every entry is validated before posting: total debits must strictly equal total credits in micro-units, accounts must be active and postable, and the target date must fall inside an open, unlocked fiscal period.
- Posted entries are immutable. To correct a posted entry, click **Reverse** (`entry_reverse`) to generate a linked counter-entry rather than mutating history.

### Bank Statements & Reconciliation

- Register corporate **Bank accounts** linked to their corresponding ledger cash accounts.
- Import **Bank statements** with opening and closing balances, then click **Post the lines** (`bank_statement_post`) to book statement lines into the bank journal.
- Use **Matches** (`reconciliation_make` / `reconciliation_undo`) to match payments against open customer or supplier invoice lines (full or partial matches).

### Fixed Assets, Tax Returns & Year-End Closing

- **Fixed assets (`asset_depreciate`):** Track equipment, vehicles, or capitalized hardware with in-service date, acquisition cost, accumulated depreciation, and automated depreciation postings.
- **Tax returns (`tax_return_compute`, `tax_return_settle`):** Compute VAT/sales tax liabilities across a filing period from posted tax-coded entries, then mark returns settled once paid.
- **Fiscal years (`fiscal_year_open`, `period_lock`, `period_unlock`, `fiscal_year_close`):** Lock completed monthly or quarterly periods to prevent backdated edits, and run **Close the year** to post the year-end profit/loss transfer entry and permanently lock the fiscal year.

<!-- mdbooklet:page-break -->
