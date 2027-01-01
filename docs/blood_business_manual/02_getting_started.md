# Getting Started & 5-Minute Walkthrough

Start the `hbiz` background service, open it in Hero Navigator (`hnav`), and walk through a complete customer-to-cash cycle in five minutes.

## 1. Launch the Service and the Screens

Blood Business runs as a managed `hero_proc` background daemon named `blood_business` (installed binary `hbiz`). Verify it is running, or start it in one command:

```bash
# Check whether blood_business is running
hbiz --status

# If not running, start it via hero_proc
hbiz --start

# Open its screens
hnav --app ~/hero/code/blood_business/services/hero_business/happs2/business
```

If you are building from source inside the repository, `make run` builds and installs `hbiz` into `~/hero/bin` and restarts the service, and `make happ` opens its screens.

## 2. Start Empty or Load the Demo Company

An empty business is filled in two ways:

1. **Companies** → **New company**: your own real company.
2. **Settings** → **Load the example company**: **Acme Robotics**, with 12 companies, 26 people, open deals, quotes, invoices, a full double-entry accounting book, cap table instruments, 16 employees, and calendar events. Only an empty business takes it.

## 3. Five-Minute Walkthrough

Follow these five steps to see how CRM, sales, finance, accounting, and calendar stay connected.

### Step 1: a company and somebody who works there

1. Open **Companies** and press **New company**. Enter a **Name** (for example, `Nordic Automation BV`), choose the type **customer**, fill in **Industry** and **Country**, and press **Make it**.
2. On the page of the company, press **All about it**, open **Links**, and under **New record for this** choose **Position (company)**. The company is filled in already; find the person, or make one first under **People**.
3. Open **Map** to see the company with all around it. Press something to put that in the middle.

### Step 2: a deal that moves through the pipeline

1. Open **Pipeline** and press **New opportunity**. Give it a name, the company, and a value (for example, `45000` and `EUR`), and press **Make it**.
2. Drag the card from **Lead** to **Qualified** or **Proposal**. Each lane says how many deals it has and what they are worth.
3. A card that is dropped on **Won** or **Lost** asks why. A lost deal needs a reason.

### Step 3: an invoice and its payment

1. Open **Invoices** and press **New invoice**. Enter a number (such as `INV-2026-0100`), the company, the two days, and the lines with quantity, price and tax.
2. Save it as a draft, open it, and add it to your accounts (`invoice_post`): the receivable and the revenue are posted in the ledger.
3. When the money comes, press **Record a payment** on the invoice. It becomes partly paid or paid.

### Step 4: the reports

1. **Ledger** → **Reports** has the trial balance, the balance sheet, profit and loss, and every posted line. **Profit & loss** shows the months, **Cash flow** the cash, the runway and the budgets, and **Open items** what is still to be received and paid.
2. Choose **This month**, **This quarter**, **This year**, **Last year**, **Everything**, or two days of your own.

### Step 5: what is due, and the work

1. Open **Calendar**. Beside the events it shows invoices that are due, contracts that end, follow-ups, and deals that should close. Drag an event to another time, or pull its end.
2. Open **All about it** on a company, person, deal, instrument, or contract and choose **Work** to start or link a project of the planner, and to tick off its tasks.

## Keys

| Key | What it does |
|---|---|
| `Cmd+K` | Find a record, a page or something to do |
| `Cmd+[` | Back to the page before |
| `Cmd+E` | The form of the record |
| `Cmd+L` | Link the record with any other |
| `Cmd+Shift+L` | The links of the record |
| `Cmd+R` | Read the page again |
| `Cmd+S` | Save the form |

On Linux it is `Ctrl` in place of `Cmd`.

<!-- mdbooklet:page-break -->
