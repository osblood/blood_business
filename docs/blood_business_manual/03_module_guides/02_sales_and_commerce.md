# Sales Pipeline & Commerce

Sales combines B2B pipeline management (`deals` and `crm`), structured quoting, marketing campaigns, shop catalog and order fulfillment (`commerce`), and professional service bookings (`business`).

## Visual Deal Pipeline

Open **Pipeline** for the board with the eight stages of a deal. Each lane displays its deal count and aggregated monetary total, while individual cards show the deal title, linked company, and deal value.

<!-- mdbooklet:image width="100%" align="center" caption="The pipeline, with what the deals of each lane are worth." -->
![Sales Pipeline Kanban Board](../img/03_sales_pipeline.png)

### Working with Deals

- **Drag to advance stages:** Grab any deal card and drop it into the next stage lane (`deal_move`).
- **Close with auditability:** A card that is dropped on **Won** or **Lost**, or that button on the page of the deal, asks why (`deal_close`). A lost deal needs a reason.
- **As a list:** **Deals** shows them as a table to search, sort and filter.
- **Weighted forecasting:** The overview adds up what the open deals are worth, and what they are worth weighted by their probability, per currency.

<!-- mdbooklet:page-break -->

## Leads, Quotes & Campaigns

| Page | Purpose | Daily Workflow |
|---|---|---|
| **Leads** | Capture early inbound or outbound inquiries with company name, rating, source, and estimated value before qualifying into a full Company + Deal. | Filter by status, qualify hot leads, and convert them into active opportunities. |
| **Quotes** | Issue formal commercial proposals linked to a company with issue date, validity window, and line totals. | Sent quotes with no response automatically surface in **Needs attention** on the Overview dashboard so no proposal goes cold. |
| **Campaigns** | Plan outbound or event marketing campaigns with kind, status, budget, and start/end dates. | Link segments and leads to measure pipeline generated per campaign. |

## Commerce Catalog & Orders

The `commerce` domain extends sales to repeatable storefront and subscription items under **All records**:

- **Shop Products (`commerce_product`):** Define SKUs, product kinds, active/draft statuses, and prices. Call **Price as the shop says it** (`product_quote`) to compute standardized pricing rules.
- **Orders (`commerce_order`):** Track buyer references, order state, exact micro-unit amounts, placement timestamps, and product line summaries alongside B2B deals.

## Professional Services, Bookings & SLAs

For service-oriented teams, the domain `business` manages, under **All records**, delivery commitments end to end:

- **Services (`prof_service`):** Publish consulting, deployment, or support offerings with hourly rates or fixed prices.
- **Availability (`service_availability`):** Configure weekly capacity, time zones, and owner availability.
- **Service Requests & Bookings (`service_request`, `service_booking`):** Track customer requests with progress percentages, due dates, booking dates, and total costs.
- **Promises / SLAs (`sla`):** Record contractual response times, resolution targets, and availability percentages linked directly to each service.

<!-- mdbooklet:page-break -->
