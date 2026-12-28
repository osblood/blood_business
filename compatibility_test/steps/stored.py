"""What the store does with a row of any type: amounts, places, blanks, references and unique values."""


def steps(c):
    base = {"name": "R&D", "code": "RD", "monthly_budget": ["eur", 5]}
    sid = c("cost_center_set", data=base)
    for code in (" EUR ", "Usd", "", "  ", "euros1", "e-r", "é", "eé", "a1b2c"):
        c("cost_center_set", data={**base, "code": f"c{code}", "monthly_budget": [code, 5]})
    # Two mistakes: which one is said?
    c("cost_center_set", data={**base, "sid": "zzzz", "monthly_budget": ["e-r", 5]})
    c("cost_center_set", data={**base, "sid": "!", "monthly_budget": ["e-r", 5]})
    c("cost_center_set", data={**base, "sid": sid, "monthly_budget": [" GBP", 7]})
    c("cost_center_list_full")
    # A place that is kept: Rust reads it, and writes it anew.
    for place in ("(50.85,4.35,10)", " ( 50.850 , 4.35 , 10 ) ", "50.85,4.35", "nowhere", "", "(99,4,1)", "(1,2,-3)", "(50.8512345678,4.35,1.5)", "(-50.8512345678,-0.0000004,65535)", "(1,2,65536)", "(1e1,+2.5,+3)", "(-0.5,-180,0)", "(nan,1,1)", "(1,2)", "( )", "("):
        c("address_set", data={"kind": ["office"], "line1": "Street 1", "city": "Ghent", "country": "BE", "location": place})
    c("address_list_full")
    # What the schema asks: @min_items, @nonblank, @ref and @unique.
    c("company_set", data={"name": "No types", "types": []})
    k = c("company_set", data={"name": "Acme", "types": ["customer"]})
    for name in ("", " ", "\u200b", "\u00a0", " Two "):
        c("company_set", data={"name": name, "types": ["customer"]})
    c("company_set", data={"name": " ", "types": ["customer"], "sid": "zzzz"})
    p = c("person_save", data={"name": "Ann"})
    c("affiliation_set", data={"person_sid": p, "company_sid": "zzzz", "role": "employee"})
    c("affiliation_set", data={"person_sid": "!", "company_sid": k, "role": "employee"})
    a = c("affiliation_set", data={"person_sid": p, "company_sid": k, "role": "employee"})
    for sid in (k, "zzzz", "!", a, k):
        c("company_delete" if sid != a else "affiliation_delete", sid=sid)
    one = {"code": "EUR", "name": "Euro", "decimals": 2}
    for x in (one, {**one, "code": "eur"}, {**one, "code": " EUR"}, {**one, "code": ""}):
        c("currency_set", data=x)
    c("company_list_full")
