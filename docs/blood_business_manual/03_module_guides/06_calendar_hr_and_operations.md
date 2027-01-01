# Calendar, Team (HR) & Planner Work

Day-to-day company execution spans three tightly connected areas: the **Calendar** grid (`calendar` domain), the **Team** HR & payroll suite (`hr` domain), and the cross-service **Work** integration with `hero_planner`.

## Unified Business Calendar

Open **Calendar** for a day, a week or a month. Drag an event to another time or pull its end; of an event that repeats only that one time changes. Beside the events it shows what is due in the company:

- **Scheduled events & recurring series:** Weekly standups, board meetings, multi-day office closures, and customer reviews (with attendee invitations via `event_add_attendee`, RSVP updates, single-occurrence skips via `event_skip_occurrence`, and full time-zone / iCalendar `.ics` import and export via `calendar_import_ics` and `calendar_get_ics`).
- **Automatic operational overlays:** Unpaid invoice due dates (`Due:`), expiring contracts (`Ends:`), scheduled CRM follow-ups (`Follow up:`), and expected deal close dates (`Should close:`) appear directly on the relevant calendar day — click any chip to jump straight to that record.
- **Calendars & Resources:** Manage shared team or department calendars and bookable physical rooms or equipment (`resource`).

<!-- mdbooklet:image width="100%" align="center" caption="The calendar of December 2026, with a weekly stand-up, board meetings, and what is due." -->
![Calendar Month View](../img/08_calendar_month.png)

## Team (HR), Recruiting & Payroll

The **Team** workspace (`hr` domain) covers the complete life of an employee:

<!-- mdbooklet:avoid-break-start -->
| Area | Records | Key Actions |
|---|---|---|
| **Organization** | **Employees**, **Departments**, **Offices** | Filter staff by status (*Active*, *On leave*, *Offboarded*), maintain department reporting trees, and track office locations and capacities. |
| **Recruiting** | **Openings**, **Candidates** | Publish open roles with salary bands and department links; track candidates through hiring stages from application to offer. |
| **Compensation & Equity** | **Pay changes**, **Share grants** | Record audited salary adjustments (`compensation_record`) with effective dates and reasons; manage employee option/share grants, strike prices, and exercised quantities. |
| **Time & Expenses** | **Leave (`time_off`)**, **Expense claims (`expense_claim`)** | Track vacation and sick leave requests; submit employee expense claims with receipts (`expense_claim_receipt_set`) and approve or refuse them (`expense_claim_decide`). Pending claims automatically show in **Needs attention**. |
| **Payroll** | **Pay runs (`pay_run`)**, **Payslips (`payslip`)** | Draft monthly pay runs (`pay_run_draft`), review individual gross/deduction/net/employer-cost payslips, set the bank account (`pay_run_bank_set`), approve (`pay_run_approve`), mark paid (`pay_run_mark_paid`), or cleanly cancel and reverse (`pay_run_cancel`). |
<!-- mdbooklet:avoid-break-end -->

## Cross-Service Work with Hero Planner

Blood Business integrates natively with `hero_planner` so operational tasks stay anchored to business records:

1. **Global Work view:** Click **Work** in the left sidebar for your to-dos and the projects of the planner, each with its tasks and a way back to the company or the deal it is for.
2. **Record-level Work tab:** Open **All about it** on a company, person, deal, instrument, or contract, and choose **Work**. Click **Start a project** to spin up a new planner project linked automatically via `external_link`, or click **Link a project** to attach an existing one.
3. **Instant task check-off:** Add new tasks and check off completed cards on the same page.
