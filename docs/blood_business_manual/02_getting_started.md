# Getting Started & 5-Minute Walkthrough

Start the `hbiz` background service, launch `hbiz_ui` or Hero Navigator (`hnav`), and walk through a complete customer-to-cash cycle in five minutes.

## 1. Launch the Service and Window

Blood Business runs as a managed `hero_proc` background daemon named `blood_business` (installed binary `hbiz`). Verify it is running, or start it in one command:

```bash
# Check whether blood_business is running
hbiz --status

# If not running, start it via hero_proc
hbiz --start

# Open the native Blood Business desktop window
hbiz_ui
```

To open the Hero Navigator Business happ instead:

```bash
hnav --app ~/hero/code/blood_business/services/hero_business/happs2/business
```

The two show the same data:

| Interface | Binary / Launch Command | Best For | Theme Support |
|---|---|---|---|
| **Native Business Window** | `hbiz_ui` (or `make ui-run`) | Daily power use: instant `⌘K` palette, interactive Relationship Map, drag-and-drop Sales Kanban, financial reports, planner integration, and the contract-driven *Every Command* explorer. | One-click **Light / Dark** toggle in the left sidebar |
| **Hero Navigator Happ** | `hnav --app services/hero_business/happs2/business` | Unified Hero workspace alongside other Hero apps inside Hero Navigator (`hnav`), featuring dedicated screens for Today, Sales, Investments, Money, Accounting, and HR. | Light & dark themes controlled by Navigator |

If you are building from source inside the repository, `make run` builds and installs `hbiz` and `hbiz_ui` into `~/hero/bin` and restarts the service, and `make ui-run` opens the window directly.

## 2. Start Empty or Load the Demo Company

When connecting to an empty database, the **Overview** screen displays two clear actions:

1. **New company** — create your own real company immediately.
2. **Load the example company** — populates a rich sample company (**Acme Robotics**) with 12 companies, 26 people, open deals, quotes, invoices, a full double-entry accounting book, cap table instruments, 16 employees, and calendar events.

You can also load the example dataset from the command line against an empty test service:

```bash
BUSINESS_SERVICE=test_business_demo hbiz_ui --load
```

## 3. Five-Minute Walkthrough

Follow these five steps in `hbiz_ui` to experience how CRM, sales, finance, accounting, and calendar stay connected automatically.

### Step 1 — Create a Company and Link a Contact

1. Click **Companies** in the left sidebar, then click **+ New company** in the top-right corner.
2. Enter a **Name** (for example, `Nordic Automation BV`), select the **Customer** type, fill in **Industry** and **Country**, and click **Create**.
3. On the new company's page, click **More** → **New person** (or create a person from **People** and click **Link**).
4. Notice that when you create a record from an existing record's **Links** panel, the link between them is pre-filled automatically.
5. Click **Map** in the sidebar to see your company centered in the live relationship graph.

### Step 2 — Add a Deal and Move It Through the Pipeline

1. Open **Sales** in the sidebar. By default, it opens on the **Pipeline** Kanban board.
2. Click **+ New deal**, link it to `Nordic Automation BV`, enter a title and deal value (for example, `EUR` and `45000`), and click **Create**.
3. Drag the deal card from **Lead** to **Qualified** or **Proposal** — or select it and press `Option+→` / `Option+←` to shift stages from the keyboard.
4. Dragging a deal into the final **Won or lost** lane opens a confirmation dialog to record the outcome and closing details.

### Step 3 — Issue an Invoice and Record Payment

1. Open **Money** in the sidebar and click **+ New invoice**.
2. Enter an invoice number (such as `INV-2026-0100`), click **Choose a company** to pick `Nordic Automation BV`, and click **Add a line**.
3. Enter a description, quantity, unit price, and tax rate (for example, `21%`), then click **Create**. Blood Business calculates net, VAT, and total in exact integer micro-units.
4. Click **Send and book** (`invoice_post`) to finalize the invoice and post the corresponding receivable and revenue lines straight into the accounting ledger.
5. When payment arrives, open the invoice and click **Record a payment**, enter the bank reference, and confirm. The status transitions automatically to **Partially paid** or **Paid**.

### Step 4 — Inspect Financial Reports

1. Open **Accounting** in the sidebar. The **Reports** tab opens directly onto **Profit and loss** for the active book.
2. Switch between **This month**, **This quarter**, **This year**, **Last year**, and **Everything** using the period selector pills.
3. Click **Balance sheet**, **By month**, **Cash flow**, **Runway**, **Open items**, **Trial balance**, or **Ledger** to verify how the posted invoice updated revenue, accounts receivable, and cash positions in real time.

### Step 5 — Review Upcoming Deadlines and Planner Work

1. Open **Calendar** to view the monthly grid. Alongside scheduled meetings, Blood Business automatically surfaces due invoices (`Due:`), ending contracts (`Ends:`), scheduled follow-ups (`Follow up:`), and expected deal closes (`Close:`).
2. Open any company, person, deal, instrument, or contract and select its **Work** tab to start or link a project in `hero_planner` and check off tasks without leaving `hbiz_ui`.

## Essential Keyboard Shortcuts & Navigation Tips

| Shortcut / Control | Action |
|---|---|
| `⌘K` (or **Search** in sidebar) | Open the universal Command Palette to jump to any record, open any tab, toggle theme, or create a new entity. |
| `Option+←` / `Option+→` | Move the focused deal card one stage backward or forward on the Sales Pipeline board. |
| **← Back** (top-left of header) | Step backward through your navigation trail across linked records. |
| **Light / Dark** (bottom-left) | Toggle immediately between Light and Dark themes; charts and cards re-skin live. |
| **Link** (record header) | Search any record across all 13 domains and link it; if multiple relation types exist, Blood Business prompts you to pick one. |
| **Every command** (sidebar) | Search and invoke any of the 797 service RPC methods through an auto-generated schema form. |

<!-- mdbooklet:page-break -->
