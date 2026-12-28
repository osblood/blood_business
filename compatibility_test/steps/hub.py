def steps(c):
    c("hub_ping")
    p = c("person_save", data={"name": "Ann Lee", "title": "CFO", "email": "ann@x.example"})
    k = c("company_set", data={"types": ["customer"], "name": "Lee Works", "industry": "steel"})
    c("affiliation_set", data={"person_sid": p, "company_sid": k, "title": "CFO", "role": "employee"})
    c("external_link_set", data={"target": "url", "address": "https://x.example", "company_sids": [k]})
    c("item_search", req={"query": "lee"})
    c("item_search", req={"query": "  "})
    c("item_search", req={"query": "LEE cfo", "limit": 1})
    c("item_search", req={"query": "lee", "kinds": ["company"]})
    c("item_links", item={"kind": "company", "sid": k})
    c("item_links", item={"kind": "note", "sid": k})
    c("item_timeline", item={"kind": "person", "sid": p})
    s = c("segment_set", data={"name": "S", "kind": "person", "person_sids": [p]})
    q = c("segment_set", data={"name": "Q", "kind": "company", "query": "steel LEE"})
    for x in (s, q, "zzzz"):
        c("segment_resolve", segment_sid=x)
    c("dashboard_get")


def demo(c):
    for q in ("a", "acme", "seed", "note", "2025", "robot", "draft"):
        c("item_search", req={"query": q, "limit": 200})
    c("activity_recent", req={"limit": 1000})
    c("activity_recent", req={})
    for kind in ("person", "company", "deal", "instrument", "contract"):
        for r in c(kind + "_list_full"):
            c("item_timeline", item={"kind": kind, "sid": r["sid"]})
            c("item_links", item={"kind": kind, "sid": r["sid"]})
    for s in c("segment_list_full"):
        c("segment_resolve", segment_sid=s["sid"])
    c("dashboard_get")
