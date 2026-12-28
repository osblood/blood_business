def steps(c):
    a = c("contact_set", data={"display_name": "Zed Ames", "org": "Acme", "tags": ["vip"], "points": [{"kind": "email", "value": "Zed@x.example", "label": "work"}]})
    b = c("contact_set", data={"display_name": "ann Bee", "first_name": "Ann"})
    g = c("group_set", data={"name": "Team"})
    for q in ("", "ANN", "zed@", "vip", "acme", "none"):
        c("contacts_search", req={"query": q})
    c("contact_set_favorite", req={"contact_sid": a, "favorite": True})
    c("contact_set_favorite", req={"contact_sid": a, "favorite": True})
    c("contact_set_favorite", req={"contact_sid": "zzzz", "favorite": True})
    c("contacts_search", req={"query": "", "favorites_only": True})
    c("group_set_membership", req={"group_sid": g, "contact_sid": b, "member": True})
    c("group_set_membership", req={"group_sid": g, "contact_sid": b, "member": True})
    c("group_set_membership", req={"group_sid": g, "contact_sid": "zzzz", "member": True})
    c("contacts_search", req={"query": "", "group_sid": g})
    c("contacts_search", req={"query": "", "group_sid": "zzzz"})
    c("group_set_membership", req={"group_sid": g, "contact_sid": b, "member": False})
    c("contacts_ping")


def demo(c):
    c("contacts_search", req={"query": ""})
    c("contacts_search", req={"query": "a", "favorites_only": True})
    for g in c("group_list_full"):
        c("contacts_search", req={"query": "", "group_sid": g["sid"]})
