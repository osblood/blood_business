# Architecture & Domain Overview

Blood Business implements the full `hero_business` service contract in Blood using a **binary-RPC-only, single-daemon architecture** paired with two native UI clients (`hbiz_ui` and the Hero Navigator `happs2/business` happ).

## System Layout

1. **Service Daemon (`hbiz`):** Speaks the Hero binary RPC protocol (`rpcbin`) exclusively over a Unix domain socket (`~/hero/var/sockets/local/blood_business/rpc_bin.sock`). It carries its own schemas, happs, and intents inside the binary (`hbiz --meta`), requiring no external checkout or HTTP server.
2. **Native Desktop Client (`hbiz_ui`):** Built with BloodHeroUI (GPU-accelerated native widgets). It connects to `blood_business` (and optionally `hero_planner` for the **Work** tab) over `rpcbin`, introspects the live service contract at startup, and polls or refreshes on live domain changes.
3. **Hero Navigator Happ (`services/hero_business/happs2/business`):** A declarative `.hview` application rendered inside `hnav` that calls the exact same `blood_business` RPC methods.

## Storage, Transactions & Multi-Vault Isolation

- **Foundry + SQLite hybrid persistence:** Durable rows are stored in Foundry under `default/_osis/business/system`, while SQLite acts as the fast local transactional working copy and query index.
- **Atomic writes:** Every mutating RPC call executes inside a single SQLite write transaction (`sql.tx_write`). If a business rule fails partway through, all changes roll back cleanly. The single intentional exception is `bank_statement_post`, which preserves successfully booked lines to match `hero_business` behavior.
- **Live change stream:** After every committed write, the server publishes an `objects.changed` notification containing the affected domain name on the `changes` stream topic, without leaking payload contents across permission boundaries.
- **Multi-vault isolation:** Requests carrying a non-zero vault ID (`who.vid != 0`) are isolated into that vault's own row space and restricted to this Hero and its administrators.
- **Exact integer currency math:** All monetary fields use `(currency, micro_units)` where `1,000,000` micro-units equal one unit of currency, guaranteeing zero floating-point drift across invoices, payroll, cap tables, and double-entry books.

## Functional Domain Map

The 13 domains cover every operational pillar of a company while sharing common identifiers (`sid`) and cross-domain reference fields:

```mindmap
# Blood Business (13 Domains)
- Relationships & Growth
  - crm (Companies, People, Quotes, Campaigns, Support)
  - deals (Pipeline & Stage Transitions)
  - contacts (Contacts & Groups)
  - commerce (Shop Products & Orders)
  - business (Services, Bookings, SLAs, Attachments)
- Financial Core
  - finance (Invoices, Budgets, Cost Centers, Projections)
  - accounting (Books, Ledger, Bank, Tax, Assets, Reports)
  - capital (Instruments, Contracts, Cap Table, FX)
- People & Operations
  - hr (Employees, Recruiting, Leave, Payroll, Expenses)
  - calendar (Calendars, Recurring Events, Resources, iCal)
- Platform & Knowledge
  - notes (Notebooks & Notes)
  - hub (External Links, Segments, Dashboard)
  - system (Demo Data, Foundry Sync, Diagnostics)
```

### What Is in Each Area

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

## RPC Surface by Domain

The compiled server dispatches **797 binary RPC methods** across the 13 domains (combining 137 custom domain actions/reports and 660 generated CRUD/query methods across 67 stored root-object types):

```chart
type   = "bar"
title  = "Binary RPC Methods per Domain (Total: 797)"
width  = 900
height = 460
x      = ["accounting", "hr", "crm", "finance", "business", "capital", "calendar", "hub", "commerce", "contacts", "notes", "deals", "system"]

[[series]]
name = "RPC Methods"
data = [142, 130, 105, 96, 74, 73, 42, 29, 26, 26, 24, 18, 12]
```

## Compatibility with Rust `hero_business`

Blood Business shares the exact `.oschema` contract, method IDs, wire encoding, and stored database file layout with the Rust `hero_business` service. Continuous compatibility tests (`make test-compat`) run identical call sequences against both implementations and compare outputs and stored rows.

The intentional behavioral differences are summarized below:

<!-- mdbooklet:avoid-break-start -->
| Area | Blood Business (`hbiz`) | Rust `hero_business` |
|---|---|---|
| **Transport** | Binary RPC (`rpc_bin.sock`) only; zero HTTP layer. | Binary RPC plus HTTP file serving. |
| **Transaction atomicity** | All write methods run all-or-nothing (except `bank_statement_post` by design). | Partial writes can remain if a multi-step call fails midway. |
| **Person merge** | `person_merge` supports merging people who hold active affiliations. | Refuses merge when an affiliation is present. |
| **Date range** | Full 64-bit timestamps (dates before 1970 and after 2106 preserved). | 32-bit timestamp range on some fields. |
| **Legacy migration** | `system_migrate_from_objects` omitted (legacy `hero_objects` retired). | Present for legacy migration. |
| **Attachments** | Uploaded files are stored in the repository/store, without an HTTP URL. | Exposes an HTTP download URL. |
| **Session identity** | `system_whoami` does not populate a `username` string. | Populates `username` when present on session. |
<!-- mdbooklet:avoid-break-end -->
