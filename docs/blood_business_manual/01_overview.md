# Overview & Capabilities

**Blood Business keeps a whole company in one place: customers, deals, invoices, accounts, shares and people.** All of it is linked, so nobody copies from one app to another. The service is called `hbiz`, and its window `hbiz_ui`.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hbiz` is one of them.

## Why we made it

An invoice belongs to a customer. The customer has a deal, the deal has a contract, and the contract has a person who signed it. In many companies these are in five apps and some spreadsheets, and somebody copies between them.

Then a customer calls about an invoice. You look up the company in one app, the deal in a second and the payment in a third. And when one of them has the old address, nobody knows which one is right.

## What it does

| Part | What you do there |
|---|---|
| **Customers** | companies, people, notes, calls to follow up, support |
| **Sales** | deals from a first word to a signed one, quotes, campaigns, a shop |
| **Money** | invoices, payments, budgets |
| **Accounting** | double entry, bank statements, VAT, depreciation, year end, and reports such as profit and loss |
| **Capital** | shares, loans, contracts and their versions, who owns what |
| **Team** | contracts, leave, pay runs, expenses |
| **Calendar** | meetings, and the days on which something is due |

<!-- mdbooklet:image width="100%" align="center" caption="Blood Business native desktop application (hbiz_ui, dark theme) showing live KPI cards, sales pipeline distribution, 12-month revenue/cost/result trends, overdue items needing attention, and top linked companies." -->
![Blood Business Native Overview](img/01_overview_ui.png)

The same data is in the Navigator, beside your other apps:

<!-- mdbooklet:image width="100%" align="center" caption="Blood Business running inside Hero Navigator (hnav, light theme) via the happs2/business app: Today overview with overdue invoice alerts, waiting quotes, and stage-by-stage pipeline bars." -->
![Blood Business in Hero Navigator](img/02_overview_hnav.png)

A demo company comes with the app, so you can try everything before you put in your own.

## How it fits together

<!-- mdbooklet:image width="100%" align="center" caption="One service and one store for the whole company" -->
![Who uses Blood Business, the parts of the company, and where the data is](svg/parts.svg)

1. You use the window `hbiz_ui`, or the pages in the Navigator. An agent uses the same methods, with the same rules.
2. `hbiz` is one service, with 13 parts. We call such a part a **domain**. For each call it looks who asks. Most is open only to an admin of this Hero. A person who works there sees their own records, such as their payslips.
3. A call writes all that it has to, or nothing. An invoice that you book is also in the accounts.
4. The rows are in Foundry, the store of a Hero. SQLite has a working copy, for quick answers.
5. Two things come from elsewhere: exchange rates from the European Central Bank, when you ask for them, and the projects and tasks of a customer, from the [planner](https://bloodos.twin.tf/apps/hplanner/).

## What makes it different

- **Everything can be linked to everything.** Press **Link** on a record, type a few letters, and choose. The **Map** shows what hangs together, and you walk through it.
- **No cent gets lost.** An amount is a currency and a whole number of millionths. All sums are made in whole numbers, and two currencies are never added up by mistake.
- **Every method has a form.** The window reads from the service what it can do, 797 methods today. A new one is there without a change in the window.
- **It is on your own machine.** Your customers and your salaries are not with another company.

Others do other things better. Large accounting packages have been in use for many years, and many get the payments from your bank by themselves. Here you bring in the bank statement. Ask your accountant before you use it for a real tax return.

## How far it is

- **It works:** all methods but one are written. That one copied data out of a store that is gone.
- **It was compared with our service in Rust:** the same calls to both, and every answer side by side.
- **It was tested under load:** 16 writers made 1600 notes and booked 160 invoices at once. The books were in balance, also after the server was killed while they wrote. When the power of a machine goes, the last second may be lost.
- **Missing:** a file that you add to a record is kept, but there is no address to open it in a browser. The automatic match of a bank statement (`bank_match`) fails when there is a payment out in it: match that one by hand.
- **Times are in UTC** in the window.

## Where to go

| You want to | Read |
|---|---|
| try it with the demo company | [Getting Started](02_getting_started.md) |
| work with customers and deals | [CRM and Contacts](03_module_guides/01_crm_and_contacts.md), [Sales and Commerce](03_module_guides/02_sales_and_commerce.md) |
| send an invoice, and keep the books | [Finance and Invoicing](03_module_guides/03_finance_and_invoicing.md), [Accounting](03_module_guides/04_accounting_and_books.md) |
| keep shares and contracts | [Capital and Governance](03_module_guides/05_capital_and_governance.md) |
| plan the days, and pay people | [Calendar, HR and Operations](03_module_guides/06_calendar_hr_and_operations.md) |
| know how it is made | [Architecture](04_architecture.md) |
| start, stop and repair it | [CLI & Service Operations](05_cli_and_operations.md) |
