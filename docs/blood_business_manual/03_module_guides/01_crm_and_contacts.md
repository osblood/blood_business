# CRM, Contacts & Relationship Map

Blood Business keeps every company, person, address, position, contact group, interaction, note, and support case in a unified graph. Instead of navigating rigid silos, you can jump from any entity directly to every record linked with it.

## Companies, People & Positions

The **Companies** and **People** workspaces (`crm` and `contacts` domains) track your entire external and internal network:

| Record Type | What It Captures | Key Actions |
|---|---|---|
| **Company** | Name, types (`Customer`, `Prospect`, `Partner`, `Fund`, `Portfolio`), industry, country, funding/lifecycle stage, and owner. | Inspect hierarchy (`company_tree`), list current staff (`company_people`), check duplicates (`company_conflicts`). |
| **Address** | Street, city, postal code, country, and kind (billing, headquarters, shipping) linked to a company or person. | Attach multiple office or delivery addresses to any organization. |
| **Person** | Full name, title, email, phone, country, and roles. | View active companies (`person_companies`), merge duplicate profiles (`person_merge`, including people with active affiliations). |
| **Position (Affiliation)** | Connects a **Person** to a **Company** with role, title, start/end dates, and primary-contact flag. | Maintains historical job changes without overwriting past records. |
| **Contact & Contact Group** | Personal/shared address book entries with favorites (`contact_set_favorite`) and color-coded mailing or team groups (`group_set_membership`). | Organize distribution lists and favorite key stakeholders. |
| **Segment** | Saved dynamic filter over companies or people (`segment_resolve`) with sharing controls. | Build reusable target lists for campaigns or reviews. |

## Universal Linking & the Relationship Map

One of the defining workflows in `hbiz_ui` is **universal cross-domain linking**:

1. **Link anything in seconds:** Open any record and click **Link** in the top header. Type a few letters of any other company, person, deal, invoice, contract, note, or file. Blood Business detects whichever record holds the reference field — and if more than one relationship is possible (for example, linking a person to a company as a *Position* vs. *Owner*), it asks which one you want.
2. **Manage all connections under Links:** Every record page includes a **Links (N)** tab listing all incoming and outgoing relationships. You can unlink records or create a new linked entity (such as a new deal or note) with the relationship pre-filled from the start.
3. **Explore visually with Map:** Click **Map** in the left sidebar (or from any record) to open the interactive radial graph. Click any surrounding node to re-center the map on that entity and trace how addresses, staff, deals, books, instruments, files, and notes connect across the company.

<!-- mdbooklet:image width="100%" align="center" caption="Interactive Relationship Map in hbiz_ui (dark theme) centered on Acme Robotics, visualizing 22 of 28 linked addresses, staff positions, deals, accounting books, capital instruments, shareholders, files, and board notes." -->
![Interactive Relationship Map](../img/04_relationship_map.png)

## Interactions, Notes, Files & Support

- **Interactions & Follow-Ups:** Log calls, emails, and meetings with a follow-up timestamp. Overdue follow-ups automatically appear in **Needs attention** on Overview and on the **Calendar** grid until you click **Follow-up done** (`interaction_done`).
- **Notes & Notebooks (`notes` domain):** Keep meeting minutes, board prep notes, and pinned briefings organized into notebooks, tagged, and linked directly to companies or deals.
- **Files, External Links & Change Requests (`business` and `hub` domains):** Attach files (`attachment_upload`), store external URLs (`external_link`), and route governance approvals via **Requests** (`change_request_file` / `change_request_decide`).
- **Support Cases (`crm` domain):** Track customer tickets with status, priority, assignee, and linked company/contact.

<!-- mdbooklet:page-break -->
