# Sales Pipeline & Commerce

The **Sales** and **Support** workspaces combine B2B pipeline management (`deals` and `crm`), structured quoting, marketing campaigns, shop catalog and order fulfillment (`commerce`), and professional service bookings (`business`).

## Visual Deal Pipeline

Open **Sales** in `hbiz_ui` to work directly on the multi-stage **Pipeline** Kanban board. Each lane displays its deal count and aggregated monetary total, while individual cards show the deal title, linked company, and deal value.

<!-- mdbooklet:image width="100%" align="center" caption="Sales Pipeline Kanban board in hbiz_ui (dark theme) showing deals across Lead, Qualified, Proposal, Negotiation, Diligence, Closing, and Won or lost lanes with live lane value summaries." -->
![Sales Pipeline Kanban Board](../img/03_sales_pipeline.png)

### Working with Deals

- **Drag to advance stages:** Grab any deal card and drop it into the next stage lane (`deal_move`). Prefer the keyboard? Focus a card and press `Option+→` or `Option+←` to shift stages.
- **Close with auditability:** Dropping a card into **Won or lost** (or clicking **Won or lost** on a deal page) opens the closing prompt (`deal_close`) so the final status and outcome are recorded cleanly.
- **Switch to table view:** Click the **Deals** tab beside **Pipeline** whenever you want to search, sort by expected close date or probability, or filter by stage pills.
- **Weighted forecasting:** In Hero Navigator (`hnav`), the **Today** overview automatically computes both gross open pipeline value and probability-weighted pipeline totals per currency.

<!-- mdbooklet:page-break -->

## Leads, Quotes & Campaigns

| Workspace Tab | Purpose | Daily Workflow |
|---|---|---|
| **Leads** | Capture early inbound or outbound inquiries with company name, rating, source, and estimated value before qualifying into a full Company + Deal. | Filter by status, qualify hot leads, and convert them into active opportunities. |
| **Quotes** | Issue formal commercial proposals linked to a company with issue date, validity window, and line totals. | Sent quotes with no response automatically surface in **Needs attention** on the Overview dashboard so no proposal goes cold. |
| **Campaigns** | Plan outbound or event marketing campaigns with kind, status, budget, and start/end dates. | Link segments and leads to measure pipeline generated per campaign. |

## Commerce Catalog & Orders

The `commerce` domain extends sales to repeatable storefront and subscription items directly under the **Sales** area:

- **Shop Products (`commerce_product`):** Define SKUs, product kinds, active/draft statuses, and prices. Call **Price as the shop says it** (`product_quote`) to compute standardized pricing rules.
- **Orders (`commerce_order`):** Track buyer references, order state, exact micro-unit amounts, placement timestamps, and product line summaries alongside B2B deals.

## Professional Services, Bookings & SLAs

For service-oriented teams, the **Support** workspace (`business` domain) manages delivery commitments end to end:

- **Services (`prof_service`):** Publish consulting, deployment, or support offerings with hourly rates or fixed prices.
- **Availability (`service_availability`):** Configure weekly capacity, time zones, and owner availability.
- **Service Requests & Bookings (`service_request`, `service_booking`):** Track customer requests with progress percentages, due dates, booking dates, and total costs.
- **Promises / SLAs (`sla`):** Record contractual response times, resolution targets, and availability percentages linked directly to each service.

<!-- mdbooklet:page-break -->
