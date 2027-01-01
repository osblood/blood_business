# Overview & Capabilities

**Blood Business** (`blood_business`) is a complete company operations suite written in the Blood language. It unifies customer relationships, sales pipelines, commerce, invoicing, double-entry accounting, capital governance, human resources, calendar scheduling, notes, and cross-record linking behind a single fast binary (`hbiz`) and native GPU desktop window (`hbiz_ui`), while remaining wire- and schema-compatible with `hero_business`.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hbiz` is one of them.

## What Blood Business Runs

One service replaces a fragmented stack of spreadsheets and standalone SaaS tools. Every company, person, deal, invoice, journal entry, shareholder contract, employee record, and calendar event lives in the same transactional database, so records link freely across departments without manual copying.

<!-- mdbooklet:image width="100%" align="center" caption="Blood Business native desktop application (hbiz_ui, dark theme) showing live KPI cards, sales pipeline distribution, 12-month revenue/cost/result trends, overdue items needing attention, and top linked companies." -->
![Blood Business Native Overview](img/01_overview_ui.png)

## Two Ways to Work

Blood Business ships with two first-class user interfaces that speak directly to the same `blood_business` binary RPC service:

| Interface | Binary / Launch Command | Best For | Theme Support |
|---|---|---|---|
| **Native Business Window** | `hbiz_ui` (or `make ui-run`) | Daily power use: instant `⌘K` palette, interactive Relationship Map, drag-and-drop Sales Kanban, financial reports, planner integration, and the contract-driven *Every Command* explorer. | One-click **Light / Dark** toggle in the left sidebar |
| **Hero Navigator Happ** | `hnav --app services/hero_business/happs2/business` | Unified Hero workspace alongside other Hero apps inside Hero Navigator (`hnav`), featuring dedicated screens for Today, Sales, Investments, Money, Accounting, and HR. | Light & dark themes controlled by Navigator |

<!-- mdbooklet:image width="100%" align="center" caption="Blood Business running inside Hero Navigator (hnav, light theme) via the happs2/business app: Today overview with overdue invoice alerts, waiting quotes, and stage-by-stage pipeline bars." -->
![Blood Business in Hero Navigator](img/02_overview_hnav.png)

<!-- mdbooklet:page-break -->

## Core Business Capabilities

Blood Business organizes company data into **13 domains** exposing **797 binary RPC methods** and **67 stored root-object types**:

<!-- mdbooklet:avoid-break-start -->
| Area | Domains | Key Records & Workflows |
|---|---|---|
| **CRM & Contacts** | `crm`, `contacts`, `hub`, `notes` | Companies, people, employment positions, contacts, groups, dynamic segments, interactions, follow-ups, notebooks, notes, and cross-record links. |
| **Sales & Commerce** | `deals`, `crm`, `commerce`, `business` | Leads, drag-and-drop deal pipeline, quotes, marketing campaigns, shop products, commerce orders, professional services, bookings, and SLAs. |
| **Finance & Invoicing** | `finance` | Sales and purchase invoices, automatic ledger posting, partial/full payment recording, budgets, cost centers, P&L plan lines, and revenue projections. |
| **Double-Entry Accounting** | `accounting` | Multi-book double-entry ledger, chart of accounts, journals, bank statement import and matching, fixed asset depreciation, VAT/tax returns, fiscal year closing, and 9 financial reports. |
| **Capital & Governance** | `capital`, `finance` | Equity/convertible/loan instruments, versioned signed contracts, capital transactions, live cap table, funding rounds, valuations, currencies, and ECB exchange rates. |
| **Team (HR) & Calendar** | `hr`, `calendar` | Employees, departments, offices, recruiting pipelines, leave tracking, pay runs and payslips, expense claims, share grants, recurring calendar events, and `.ics` import/export. |
| **System & Vaults** | `system` | Demo company seeding, Foundry synchronization, vault isolation, and session diagnostics. |
<!-- mdbooklet:avoid-break-end -->

## Key Design Guarantees

- **Exact integer money arithmetic:** Every monetary value is stored as a `(currency, micro_units)` pair where `1.00` unit equals `1,000,000` micro-units. Totals never drift from floating-point rounding, and currencies are never silently mixed.
- **All-or-nothing transactions:** Every write call runs inside a single SQLite write transaction backed by durable Foundry storage (`default/_osis/business/system`). Failed operations leave zero partial state.
- **Universal linking and navigation:** From any record in `hbiz_ui`, click **Link** to connect it to any other entity across all 13 domains, inspect all incoming and outgoing references under **Links**, or explore the live neighborhood graph in **Map**.
- **Contract-driven completeness:** `hbiz_ui` reads the full service schema directly from `hbiz` at startup, meaning every single RPC method is immediately available with an auto-generated form under **Every command**.
