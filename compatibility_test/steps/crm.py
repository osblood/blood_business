import time

# One for both services.
NOW = int(time.time())
OLD = 1700000000
DAY = 86400
ROWS = [
    ("crm", "company person affiliation interaction lead activity quote campaign support_case"), ("deals", "deal"), ("capital", "contract contract_version"),
    ("notes", "note notebook"), ("hub", "external_link segment"), ("business", "attachment change_request"), ("finance", "shareholder invoice"),
    ("hr", "employee expense_claim payslip cost_center"), ("calendar", "calendar event"), ("contacts", "contact"), ("commerce", "commerce_order"), ("accounting", "partner"),
]


def all_rows(c):
    for _, names in ROWS:
        for name in names.split():
            c(f"{name}_list_full")


def named_everywhere(c, who, other):
    """One row of every type that names a person, naming this one in each place that can."""
    firm = c("company_set", data={"name": "Owned", "types": ["customer"], "owner_sid": who})
    c("person_save", data={"name": "Report", "owner_sid": who})
    lead = c("lead_set", data={"name": "L", "status": "new", "owner_sid": who, "converted_person_sid": who})
    c("activity_set", data={"subject": "A", "kind": "call", "priority": "low", "owner_sid": who, "person_sid": who, "lead_sid": lead})
    c("quote_set", data={"number": "Q1", "status": "draft", "issue_date": OLD, "person_sid": who, "owner_sid": who, "subtotal": ["eur", 1], "tax": ["eur", 0], "total": ["eur", 1]})
    c("campaign_set", data={"name": "Ads", "kind": "ads", "status": "active", "owner_sid": who})
    c("support_case_set", data={"number": "S1", "subject": "Help", "status": "open", "priority": "high", "opened_at": OLD, "person_sid": who, "owner_sid": who})
    c("interaction_set", data={"subject": "Met both", "channel": "meeting", "direction": "outbound", "at": OLD, "person_sids": [other, who, other], "logged_by_sid": who})
    c("interaction_set", data={"subject": "Met one", "channel": "meeting", "direction": "outbound", "at": OLD, "person_sids": [who], "logged_by_sid": other})
    c("deal_set", data={"name": "D", "kind": "sale", "value": ["eur", 1], "person_sids": [who, other], "owner_sid": who})
    deal = c("contract_set", data={"name": "K", "amount": ["eur", 1], "holder_person_sid": who, "signer_sids": [other, who]})
    c("contract_version_add", req={"contract_sid": deal, "title": "First", "signers": [who, other]})
    book = c("notebook_set", data={"name": "N", "owner_sid": who})
    c("note_set", data={"body": "b", "notebook_sid": book, "author_sid": who, "person_sids": [who]})
    c("external_link_set", data={"target": "url", "address": "https://example.org", "person_sids": [who, other]})
    c("segment_set", data={"name": "S", "kind": "person", "person_sids": [who, other], "owner_sid": who})
    c("attachment_set", data={"name": "a.txt", "person_sids": [who]})
    c("change_request_file", req={"summary": "Please", "for_person_sid": who, "subject": "person", "subject_sid": who})
    c("shareholder_save", holder={"name": "H", "holder_type": "founder", "person_sid": who, "invested": ["eur", 0], "since": OLD})
    c("invoice_save", invoice={"number": "I1", "kind": "sales", "status": "draft", "company_sid": firm, "person_sid": who, "issue_date": OLD, "due_date": OLD, "subtotal": ["eur", 1], "tax": ["eur", 0], "total": ["eur", 1], "paid": ["eur", 0]})
    e = c("employee_save", data={"person_sid": who, "employee_no": "E-1", "employment_type": "fulltime", "status": "active", "start_date": OLD, "salary": ["eur", 1], "salary_period": "monthly", "fte": 1.0})
    e = e["sid"] if isinstance(e, dict) else e
    c("cost_center_set", data={"code": "CC", "name": "Costs", "owner_sid": who, "monthly_budget": ["eur", 0]})
    c("expense_claim_submit", req={"date": OLD, "amount": ["eur", 1], "category": "travel"})
    run = c("pay_run_draft", req={"period_start": OLD, "period_end": OLD + 30 * DAY, "pay_date": OLD + 28 * DAY, "currency": "eur"})
    slip = (c("payslip_list_full") or [{}])[0]
    c("payslip_save", data={**slip, "lines": []})
    days = c("calendar_set", data={"name": "Cal", "owner_person_sid": who})
    c("event_set", data={"title": "E", "calendar_sid": days, "start_time": OLD, "end_time": OLD + 60, "status": "published", "priority": "normal", "transparency": "busy", "organizer_sid": who, "attendees": [
        {"person_sid": who, "status": "pending", "required": True, "admin": False, "log": []}, {"person_sid": other, "invited_by_sid": who, "status": "pending", "required": True, "admin": False, "log": []}]})
    c("contact_set", data={"display_name": "C", "person_sid": who})
    product = c("commerce_product_save", data={"sku": "P", "name": "P", "kind": "service", "status": "active", "price": ["eur", 1]})
    c("commerce_order_set", data={"buyer_sid": who, "product_sid": product["sid"], "amount": ["eur", 1], "state": "paid", "placed_at": OLD, "settled_at": OLD})
    book = c("book_set", data={"name": "Books", "framework": "be_gaap", "country": "BE", "currency": "eur", "accounts": {}, "tax_filing": "none", "fy_start_month": 1, "status": "active"})
    c("partner_set", data={"book_sid": book, "name": "P", "role": "customer", "person_sid": who, "payment_days": 0, "is_1099": False, "active": True})


def steps(c):
    now = NOW
    c("crm_ping")
    c("person_me")
    ann = c("person_save", data={"name": "Ann", "username": "  ann.x ", "pubkey": " AA11 ", "email": "ann@example.org"})
    bob = c("person_save", data={"name": "Bob", "username": "", "emails": ["bob@example.org"], "roles": ["investor"], "tags": ["one"]})
    for name in ("ANN.X", " Ann.x", "   ", "\t", "\u00a0", "\u00a0ann.x", "\u00c9mile", "\u00e9mile"):
        c("person_save", data={"name": "Other", "username": name})
    c("person_save", data={"name": " "})
    c("person_save", data={"name": "Ann two", "sid": ann, "username": "Ann.X"})
    c("person_save", data={"name": "Nobody", "sid": "zzzz", "username": "nobody"})
    c("person_save", data={"name": "Blank", "sid": "", "username": "blank"})
    c("person_save", data={"name": "Blank", "sid": " ", "username": "blank2"})
    c("person_save", data={"name": "Owned", "owner_sid": "zzzz"})
    c("person_set", data={"name": "Direct"})
    c("person_list_full")
    for key in ("aa11", " Aa11", "", "  ", "bb22"):
        c("person_by_pubkey", pubkey=key)

    top = c("company_set", data={"name": "Top", "types": ["holding"]})
    low = c("company_set", data={"name": "Low", "types": ["ours"], "parent_sid": top})
    side = c("company_set", data={"name": "Side", "types": ["ours"], "parent_sid": top})
    deep = c("company_set", data={"name": "Deep", "types": ["fund"], "parent_sid": low})
    for sid in (top, low, deep, "zzzz", ""):
        c("company_tree", company_sid=sid)
    c("company_set", data={"sid": top, "name": "Top", "types": ["holding"], "parent_sid": deep})
    c("company_tree", company_sid=low)
    c("company_set", data={"sid": side, "name": "Side", "types": ["ours"], "parent_sid": side})
    c("company_tree", company_sid=side)
    for sid in (top, "zzzz", ""):
        c("company_conflicts", company_sid=sid)

    def works(who, where, **more):
        return c("affiliation_set", data={"person_sid": who, "company_sid": where, "role": "advisor", **more})

    works(ann, low)
    works(ann, top, primary=True)
    works(ann, low, primary=True, until=now + 30 * DAY)
    works(ann, deep, until=now - 30 * DAY)
    works(bob, low)
    works(bob, low)
    for sid in (low, top, deep, "zzzz"):
        c("company_people", company_sid=sid)
    for sid in (ann, bob, "zzzz"):
        c("person_companies", person_sid=sid)

    def talk(subject, **more):
        return c("interaction_set", data={"subject": subject, "channel": "call", "direction": "inbound", "at": OLD, **more})

    late = talk("late", follow_up_at=now - 2 * DAY, logged_by_sid=ann)
    talk("soon", follow_up_at=now + 3 * DAY, logged_by_sid=bob)
    talk("later", follow_up_at=now + 20 * DAY)
    talk("later still, of the same time", follow_up_at=now + 20 * DAY)
    talk("done", follow_up_at=now - DAY, follow_up_done=True)
    talk("nothing to follow up")
    for req in ({}, {"days": 0}, {"days": 30}, {"days": 30, "owner_sid": ann}, {"days": 4294967295}, {"owner_sid": " "}):
        c("interaction_followups", req=req)
    c("interaction_done", interaction_sid=late)
    c("interaction_done", interaction_sid=late)
    c("interaction_done", interaction_sid="zzzz")
    c("interaction_followups", req={"days": 0})

    gone = c("person_save", data={"name": "Ann again", "email": "ann2@example.org", "emails": ["ann@example.org", "bob@example.org", " ", "x@example.org"], "phone": "+32", "username": "ann.two",
                                  "pubkey": "cc33", "title": "CTO", "country": "BE", "about": "same person", "roles": ["investor", "founder"], "tags": ["one", "two"]})
    named_everywhere(c, gone, bob)
    all_rows(c)
    c("person_merge", req={"keep_sid": ann, "drop_sid": ann})
    c("person_merge", req={"keep_sid": "zzzz", "drop_sid": "zzzz"})
    c("person_merge", req={"keep_sid": "zzzz", "drop_sid": gone})
    c("person_merge", req={"keep_sid": bob, "drop_sid": "zzzz"})
    c("person_merge", req={"keep_sid": bob, "drop_sid": gone})
    all_rows(c)
    c("person_find", params={"username": {"op": "eq", "value": "ann.two"}})
    c("interaction_find", params={"person_sids": {"op": "eq", "value": bob}})
    c("person_get", sid=gone)
    # The one that stays has a name and an email of its own, and is owned by the one that goes.
    other = c("person_save", data={"name": "Ann once more", "username": "ann.three", "email": "ann3@example.org", "owner_sid": ann, "address_sids": []})
    c("person_save", data={"name": "Ann", "sid": ann, "username": "ann.x", "email": "ann@example.org", "owner_sid": other})
    c("person_merge", req={"keep_sid": ann, "drop_sid": other})
    c("person_list_full")
    c("person_save", data={"name": "Free again", "username": "ann.three"})


def demo(c):
    c("person_me")
    people, firms = c("person_list_full") or [], c("company_list_full") or []
    for p in people:
        c("person_companies", person_sid=p["sid"])
        c("person_by_pubkey", pubkey=p["pubkey"])
        c("interaction_followups", req={"days": 365, "owner_sid": p["sid"]})
    for f in firms:
        c("company_people", company_sid=f["sid"])
        c("company_tree", company_sid=f["sid"])
        c("company_conflicts", company_sid=f["sid"])
    for days in (0, 7, 30, 3650):
        c("interaction_followups", req={"days": days})
    all_rows(c)
    # Rust merges nobody away who works somewhere.
    works = [a["person_sid"] for a in c("affiliation_list_full") or []]
    idle = [p["sid"] for p in people[1:] if p["sid"] not in works]
    if idle:
        c("person_merge", req={"keep_sid": people[0]["sid"], "drop_sid": idle[0]})
        all_rows(c)
