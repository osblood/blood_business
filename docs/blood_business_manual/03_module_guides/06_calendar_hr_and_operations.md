# Calendar, Team (HR) & Planner Work

Day-to-day company execution spans three tightly connected areas: the **Calendar** grid (`calendar` domain), the **Team** HR & payroll suite (`hr` domain), and the cross-service **Work** integration with `hero_planner`.

## Unified Business Calendar

Open **Calendar** in `hbiz_ui` to view the interactive **Month** grid. Unlike a standalone calendar app, Blood Business merges scheduled events with live operational deadlines from across your company:

- **Scheduled events & recurring series:** Weekly standups, board meetings, multi-day office closures, and customer reviews (with attendee invitations via `event_add_attendee`, RSVP updates, single-occurrence skips via `event_skip_occurrence`, and full time-zone / iCalendar `.ics` import and export via `calendar_import_ics` and `calendar_get_ics`).
- **Automatic operational overlays:** Unpaid invoice due dates (`Due:`), expiring contracts (`Ends:`), scheduled CRM follow-ups (`Follow up:`), and expected deal close dates (`Close:`) appear directly on the relevant calendar day — click any chip to jump straight to that record.
- **Calendars & Resources:** Manage shared team or department calendars and bookable physical rooms or equipment (`resource`).

<!-- mdbooklet:image width="100%" align="center" caption="Calendar workspace in hbiz_ui (light theme) showing December 2026 with recurring weekly standups, board meetings, holiday office closures, and color-coded invoice due dates overlaid directly on December 25." -->
![Calendar Month View](../img/08_calendar_month.png)

## Team (HR), Recruiting & Payroll

The **Team** workspace (`hr` domain) covers the complete employee lifecycle across 11 tabs:

<!-- mdbooklet:avoid-break-start -->
| Area | Tabs & Records | Key Actions |
|---|---|---|
| **Organization** | **Employees**, **Departments**, **Offices** | Filter staff by status (*Active*, *On leave*, *Offboarded*), maintain department reporting trees, and track office locations and capacities. |
| **Recruiting** | **Openings**, **Candidates** | Publish open roles with salary bands and department links; track candidates through hiring stages from application to offer. |
| **Compensation & Equity** | **Pay changes**, **Share grants** | Record audited salary adjustments (`compensation_record`) with effective dates and reasons; manage employee option/share grants, strike prices, and exercised quantities. |
| **Time & Expenses** | **Leave (`time_off`)**, **Expense claims (`expense_claim`)** | Track vacation and sick leave requests; submit employee expense claims with receipts (`expense_claim_receipt_set`) and approve or refuse them (`expense_claim_decide`). Pending claims automatically show in **Needs attention**. |
| **Payroll** | **Pay runs (`pay_run`)**, **Payslips (`payslip`)** | Draft monthly pay runs (`pay_run_draft`), review individual gross/deduction/net/employer-cost payslips, set the bank account (`pay_run_bank_set`), approve (`pay_run_approve`), mark paid (`pay_run_mark_paid`), or cleanly cancel and reverse (`pay_run_cancel`). |
<!-- mdbooklet:avoid-break-end -->

## Cross-Service Work with Hero Planner

Blood Business integrates natively with `hero_planner` (`PLANNER_SERVICE`, default `hero_planner`) so operational tasks stay anchored to business records:

1. **Global Work view:** Click **Work** in the left sidebar to manage personal to-dos and see every linked planner project with completion progress bars, warning signals, next milestone dates, and clickable pills back to the associated company or deal.
2. **Record-level Work tab:** Open any **Company**, **Person**, **Deal**, **Instrument**, or **Contract** and switch to its **Work** tab. Click **Start a project** to spin up a new planner project linked automatically via `external_link`, or click **Link a project** to attach an existing one.
3. **Instant task check-off:** Add new tasks and check off completed cards right inside `hbiz_ui` without switching windows.
