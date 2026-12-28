D = 86400
Y = 1735689600  # 2025-01-01


def eur(v):
    return ["eur", round(v * 1000000)]


def line(account, v, **more):
    return {"account_sid": account, "debit": eur(max(v, 0)), "credit": eur(max(-v, 0)), **more}


def signed(v):
    return {"amount": eur(abs(v)), "negative": v < 0}


def new_book(c, name="Acme", template="be_pcmn", **more):
    b = c("book_set", data={"name": name, "legal_name": name, "country": "BE", "framework": "be_gaap", "currency": "EUR", "tax_filing": "quarterly", "fy_start_month": 1, "accounts": {}, "status": "active", **more})
    c("book_setup", req={"book_sid": b, "template": template})
    return b


def by_code(c, method, book):
    return {x["code"]: x["sid"] for x in c(method) if x["book_sid"] == book}


def steps(c):
    c("accounting_ping")
    k = c("company_set", data={"types": ["customer"], "name": "Client", "country": "be", "vat_number": "BE1"})
    b = new_book(c)
    c("book_setup", req={"book_sid": b, "template": "be_pcmn"})
    c("book_setup", req={"book_sid": "zzzz", "template": "be_pcmn"})
    us = new_book(c, "Other", "us_gaap")
    c("book_get", sid=b)
    c("book_get", sid=us)
    a, j, t = by_code(c, "account_list_full", b), by_code(c, "journal_list_full", b), by_code(c, "tax_code_list_full", b)
    ua, uj = by_code(c, "account_list_full", us), by_code(c, "journal_list_full", us)
    years(c, b)
    y = c("fiscal_year_list_full")[0]["sid"]
    entries(c, b, a, j, t, ua, uj, y)
    chart(c, b, a, t)
    invoices(c, b, us, a, j, k)
    matching(c, b, a, j)
    bank(c, b, a, j)
    assets(c, b, a, j)
    tax(c, b, a, j, t)
    reports(c, b, us, a)
    c("fiscal_year_close", sid=y)
    for e in c("journal_entry_list_full"):
        if e["status"] == "draft":
            c("entry_discard", sid=e["sid"])
    c("fiscal_year_close", sid=y)
    c("fiscal_year_close", sid=y)
    c("period_lock", req={"fiscal_year_sid": y, "period": "2025-01"})
    c("fiscal_year_close", sid="zzzz")
    reports(c, b, us, a)
    # Last: Rust uses up a sid for an entry that it books by itself and then refuses.
    c("asset_depreciate", req={"book_sid": b, "until": Y + 800 * D})
    c("invoice_post", req={"sid": invoice(c, k, "L1", [("Work", 100, {"tax_pct": 21.0})], 21), "book_sid": b})
    s = c("bank_statement_list_full")[0]
    s = c("bank_statement_set", data={**s, "sid": None, "status": "open", "lines": [{"date": Y, "amount": signed(-20), "account_sid": a["650000"]}, {"date": Y, "amount": signed(5), "account_sid": a["6"]}]})
    c("bank_statement_post", sid=s)
    c("bank_statement_get", sid=s)


def years(c, b):
    c("fiscal_year_open", req={"book_sid": b, "start": Y + 5000, "months": 12})
    c("fiscal_year_open", req={"book_sid": b, "start": Y + 200 * D, "months": 12})
    c("fiscal_year_open", req={"book_sid": b, "start": Y, "months": 0})
    c("fiscal_year_open", req={"book_sid": b, "start": Y, "months": 25})
    c("fiscal_year_open", req={"book_sid": b, "name": "Short", "start": 1767225600 + 30 * D, "months": 3})
    y = c("fiscal_year_list_full")[0]["sid"]
    for p in ("2025-12", "2025-12", "2024-01"):
        c("period_lock", req={"fiscal_year_sid": y, "period": p})
    c("period_unlock", req={"fiscal_year_sid": y, "period": "2025-12"})
    c("period_lock", req={"fiscal_year_sid": y, "period": "2025-02"})


def draft(b, journal, date, lines, **more):
    return {"book_sid": b, "journal_sid": journal, "date": date, "status": "draft", "source": "manual", "lines": lines, **more}


def entries(c, b, a, j, t, ua, uj, y):
    good = [line(a["550000"], 100), line(a["100000"], -100)]
    e = c("entry_save", entry=draft(b, j["OD"], Y + 5 * D + 100, good, description="Capital", number="X", posted_by="me"))
    c("entry_check", entry=e)
    p = c("entry_post", sid=e["sid"])
    c("entry_post", sid=e["sid"])
    c("entry_check", entry=p)
    c("entry_save", entry=p)
    c("entry_discard", sid=e["sid"])
    c("journal_entry_set", data=p)
    c("entry_save", entry=draft(b, "", Y, good))
    c("entry_save", entry=draft("zzzz", j["OD"], Y, good))
    c("entry_post", sid="zzzz")
    # all that can be against an entry
    for bad in (
        draft("zzzz", j["OD"], Y, good),
        draft(b, "zzzz", Y, good),
        draft(b, uj["CLO"] if "CLO" in uj else list(uj.values())[0], Y, good),
        draft(b, j["OD"], Y - D, good[:1]),
        draft(b, j["OD"], Y + 40 * D, [line(a["6"], 5), line(ua[list(ua)[-1]], -4)]),
        draft(b, j["OD"], Y, [{**line(a["550000"], 5), "credit": eur(5)}, line(a["550000"], 0)]),
        draft(b, j["OD"], Y, [{**line(a["550000"], 5), "debit": ["usd", 5000000]}, line(a["100000"], -5)]),
        draft(b, j["OD"], Y, [line(a["550000"], 5, partner_sid="zzzz", tax_sid="zzzz", rate=5), line(a["100000"], -5, amount_currency=["usd", 5])]),
        draft(b, j["OD"], 1767225600 + 5 * D, good),
        draft(b, j["OD"], Y, []),
    ):
        c("entry_check", entry=bad)
    d = c("entry_save", entry=draft(b, j["OD"], Y - 9 * D, good))
    c("entry_post", sid=d["sid"])
    c("entry_save", entry={**d, "book_sid": list(ua)[0], "sid": d["sid"]})
    c("entry_discard", sid=d["sid"])
    r = c("entry_reverse", req={"entry_sid": e["sid"], "date": Y + 9 * D, "reason": "wrong"})
    c("entry_reverse", req={"entry_sid": e["sid"], "date": Y + 9 * D, "reason": "again"})
    c("journal_entry_get", sid=e["sid"])
    e = c("entry_save", entry=draft(b, j["OD"], Y + 3 * D, [line(a["610000"], 50, tax_sid=t["A21"]), line(a["411000"], 10.5, tax_sid=t["A21"], tax_base=eur(50)), line(a["550000"], -60.5)]))
    c("entry_post", sid=e["sid"])
    late = c("entry_save", entry=draft(b, j["OD"], Y + 40 * D, good))
    c("entry_post", sid=late["sid"])


def chart(c, b, a, t):
    x = c("account_get", sid=a["610000"])
    c("account_save", data={**x, "name": "Rent", "description": "all rent"})
    c("account_save", data={**x, "kind": "asset", "code": "9", "name": "New"})
    c("account_save", data={**x, "active": False})
    x = c("account_get", sid=a["100000"])
    c("account_save", data={**x, "active": False})
    x = c("account_get", sid=a["400000"])
    c("account_save", data={**x, "active": False})
    n = c("account_save", data={"book_sid": b, "code": "616100", "name": "Hosting", "kind": "expense", "role": "other", "parent_sid": a["6"], "postable": True, "active": True})
    c("account_save", data={**x, "sid": "zzzz"})
    m = c("account_save", data={"book_sid": b, "code": "451900", "name": "Other VAT", "kind": "liability", "role": "tax_payable", "postable": True, "active": True})
    c("tax_code_save", data={"book_sid": b, "code": "V1", "name": "One", "kind": "vat", "scope": "sale", "rate": 1.0, "account_sid": m, "deductible_pct": 100.0, "active": True})
    for s in (n, m, a["6"], a["400000"], a["610000"], "zzzz"):
        c("account_remove", sid=s)
    x = c("tax_code_get", sid=t["A21"])
    c("tax_code_save", data={**x, "name": "In use"})
    c("tax_code_save", data={**x, "rate": 22.0, "deductible_pct": 50.0})
    c("tax_code_save", data={**x, "sid": "zzzz"})
    x = c("tax_code_get", sid=t["A12"])
    c("tax_code_save", data={**x, "deductible_pct": 50.0})
    for s in (t["A21"], t["V12"], "zzzz"):
        c("tax_code_remove", sid=s)
    c("account_set", data=c("account_get", sid=a["610000"]))


def invoice(c, k, number, lines, tax, kind="sales", total=None, currency="eur", **more):
    amounts = [{"description": d, "quantity": 1.0, "unit_price": [currency, round(v * 1000000)], "amount": [currency, round(v * 1000000)], **x} for d, v, x in lines]
    subtotal = sum(x["amount"][1] for x in amounts)
    tax = round(tax * 1000000)
    data = {"number": number, "kind": kind, "status": "draft", "company_sid": k, "issue_date": Y + 10 * D, "due_date": Y + 24 * D, "lines": amounts, "subtotal": [currency, subtotal], "tax": [currency, tax], "total": [currency, subtotal + tax if total is None else round(total * 1000000)], "paid": [currency, 0], **more}
    got = c("invoice_save", invoice=data)
    return got["sid"] if got else None


def invoices(c, b, us, a, j, k):
    c("bank_account_set", data={"book_sid": b, "name": "Main", "currency": "EUR", "account_sid": a["550000"], "journal_sid": j["BNK1"], "active": True})
    dollars = c("bank_account_set", data={"book_sid": b, "name": "Dollars", "currency": "USD", "account_sid": a["550000"], "journal_sid": j["BNK1"], "active": False})
    x21, x6 = {"tax_pct": 21.0}, {"tax_pct": 6.0}
    s1 = invoice(c, k, "S1", [("Work", 1000, x21), ("Book", 33.33, x6), ("", 10, {})], 212.01)
    post = lambda sid, book=b: c("invoice_post", req={"sid": sid, "book_sid": book})
    pay = lambda sid, v, ref, bank="", cur="eur": c("invoice_payment_record", req={"sid": sid, "amount": [cur, round(v * 1000000)], "date": Y + 20 * D, "bank_account_sid": bank, "reference": ref})
    pay(s1, 5, "r0")
    post("zzzz")
    post(s1, us)
    post(s1)
    post(s1)
    post(s1, us)
    pay(s1, 500, " r1 ")
    pay(s1, 500, "r1")
    pay(s1, 5000, "r2")
    pay(s1, 5, "")
    pay(s1, 0, "r3")
    pay(s1, 5, "r3", cur="usd")
    pay(s1, 5, "r3", bank=dollars)
    pay(s1, 5, "r3", bank="zzzz")
    c("invoice_cancel", req={"sid": s1, "date": Y + 21 * D, "reason": "no"})
    pay(s1, 755.34, "r2")
    c("invoice_get", sid=s1)
    cc = c("cost_center_set", data={"code": "IT", "name": "Machines", "monthly_budget": eur(0)})
    p1 = invoice(c, k, "P1", [("Car", 100, {**x21, "account_sid": a["615000"]}), ("Tool", 10, {"tax_pct": 12.0})], 22.2, kind="purchase", cost_center_sid=cc)
    post(p1)
    pay(p1, 132.2, "r4")
    s2 = invoice(c, k, "S2", [("Work", 100, x21)], 21)
    post(s2)
    c("invoice_cancel", req={"sid": s2, "date": Y + 21 * D, "reason": "no"})
    c("invoice_cancel", req={"sid": s2, "date": Y + 21 * D, "reason": "no"})
    post(s2)
    pay(s2, 1, "x")
    s3 = invoice(c, k, "S3", [("Work", 100, x21)], 21)
    c("invoice_cancel", req={"sid": s3, "date": Y, "reason": ""})
    for n, args in enumerate([((("Work", 100, {"tax_pct": 5.5}),), 5.5), ((("Work", 100, x21),), 22), ((("Work", 100, x21),), 20.99), ((("Free", 100, {}),), 1)]):
        post(invoice(c, k, f"S4{n}", list(args[0]), args[1]))
    post(invoice(c, k, "S5", [("Work", 100, x21)], 21, total=5))
    post(invoice(c, k, "S6", [], 0))
    post(invoice(c, k, "S7", [("Work", 100, x21)], 21, currency="usd"))
    invoice(c, "zzzz", "S8", [("Work", 100, x21)], 21)
    c("partner_list_full")
    c("journal_entry_list_full")
    c("reconciliation_list_full")


def matching(c, b, a, j):
    def booked(v, day):
        e = c("entry_save", entry=draft(b, j["OD"], Y + day * D, [line(a["440000"], v), line(a["499000"], -v)]))
        return c("entry_post", sid=e["sid"])["sid"]

    p, q, r = booked(100, 100), booked(-60, 101), booked(-70, 102)
    make = lambda items, **m: c("reconciliation_make", req={"book_sid": b, "items": [{"entry_sid": s, "line": n} for s, n in items], **m})
    make([(p, 0)])
    make([(p, 0), (p, 0)])
    make([(p, 0), (q, 0)])
    make([(p, 0), (q, 1)])
    make([(p, 0), (q, 9)])
    make([(p, 0), ("zzzz", 0)])
    one = make([(p, 0), (q, 0)], partial=True)
    two = make([(r, 0), (p, 0)], partial=True)
    make([(p, 0), (r, 0)], partial=True)
    c("report_open_items", req={"book_sid": b, "as_of": Y + 101 * D})
    c("report_open_items", req={"book_sid": b, "as_of": Y + 300 * D, "account_sid": a["440000"]})
    c("reconciliation_undo", sid=one["sid"])
    c("reconciliation_undo", sid=two["sid"])
    c("reconciliation_undo", sid=one["sid"])
    c("reconciliation_undo", sid="zzzz")
    c("journal_entry_get", sid=p)
    make([(q, 1), (r, 1), (p, 1)], partial=True)


def bank(c, b, a, j):
    m = [x["sid"] for x in c("bank_account_list_full")]
    st = {"book_sid": b, "bank_account_sid": m[0], "number": "2025-1", "date": Y + 60 * D, "source": "manual", "status": "open", "start_balance": signed(10), "end_balance": signed(-5)}
    rows = [{"date": Y + 61 * D, "amount": signed(-20), "account_sid": a["650000"], "communication": "Interest"}, {"date": Y + 62 * D, "amount": signed(5), "account_sid": a["750000"], "counterparty": "Bank"}, {"date": Y + 62 * D, "amount": signed(0)}]
    s = c("bank_statement_set", data={**st, "lines": rows[:2]})
    c("bank_statement_post", sid=s)
    c("bank_statement_post", sid=s)
    s = c("bank_statement_set", data={**st, "lines": rows, "end_balance": signed(7)})
    c("bank_statement_post", sid=s)
    c("bank_statement_get", sid=s)
    c("bank_statement_post", sid=c("bank_statement_set", data={**st, "bank_account_sid": m[1], "lines": rows}))
    c("bank_statement_post", sid="zzzz")


def assets(c, b, a, j):
    x = {"book_sid": b, "code": "A1", "name": "Laptop", "acquisition_date": Y, "in_service_date": Y + 14 * D, "cost": eur(1000), "salvage": eur(100), "method": "straight_line", "life_months": 36, "asset_account_sid": a["240000"], "accum_account_sid": a["240900"], "expense_account_sid": a["630000"], "journal_sid": j["OD"], "depreciated": eur(0), "status": "active"}
    c("fixed_asset_set", data=x)
    c("fixed_asset_set", data={**x, "code": "A2", "method": "declining_balance", "declining_rate": 40.0, "life_months": 5})
    c("fixed_asset_set", data={**x, "code": "A3", "method": "none"})
    for until in (Y + 100 * D, Y + 100 * D, Y + 200 * D):
        c("asset_depreciate", req={"book_sid": b, "until": until})
    c("fixed_asset_list_full")
    c("asset_depreciate", req={"book_sid": "zzzz", "until": Y})


def tax(c, b, a, j, t):
    r = {"book_sid": b, "kind": "vat", "period_start": Y, "period_end": Y + 89 * D, "payable": signed(0), "status": "draft"}
    s = c("tax_return_set", data=r)
    x = c("tax_return_compute", sid=s)
    settle = lambda sid, pay, **m: c("tax_return_settle", req={"sid": sid, "date": Y + 110 * D, "pay": pay, **m})
    settle(s, False)
    c("tax_return_set", data={**x, "status": "filed"})
    c("tax_return_compute", sid=s)
    o = c("tax_return_set", data={**x, "sid": None, "status": "filed"})
    w = c("tax_return_set", data={**x, "sid": None, "status": "filed", "payable": signed(1), "period_start": Y + 200 * D, "period_end": Y + 250 * D})
    settle(s, False)
    settle(o, False)
    settle(w, False)
    settle(s, True)
    settle(s, True)
    settle("zzzz", True)
    c("journal_entry_list_full")
    c("reconciliation_list_full")


def reports(c, b, us, a):
    cc = c("cost_center_set", data={"code": "R1", "name": "Research", "monthly_budget": eur(100)})
    c("cost_center_set", data={"code": "A9", "name": "Sales", "monthly_budget": eur(0)})
    c("budget_set", data={"name": "Q1", "cost_center_sid": cc, "period_start": Y, "period_end": Y + 80 * D, "planned": eur(900)})
    for book in (b, us, "zzzz"):
        for r in ({"to": Y + 364 * D}, {"from": Y + 31 * D, "to": Y + 180 * D + 7}, {"from": Y + 50 * D, "to": Y + 40 * D}):
            for m in ("trial_balance", "balance_sheet", "profit_loss", "ledger", "monthly", "cash_flow", "budget_vs_actual"):
                c("report_" + m, req={"book_sid": book, **r})
        c("report_open_items", req={"book_sid": book, "as_of": Y + 364 * D})
        for m in (None, 0, 1, 7, 500):
            c("report_runway", req={"book_sid": book, "as_of": Y + 90 * D, **({} if m is None else {"months": m})})
    c("report_ledger", req={"book_sid": b, "to": Y + 364 * D, "account_sid": a["550000"]})
    for p in c("partner_list_full"):
        c("report_ledger", req={"book_sid": b, "to": Y + 364 * D, "partner_sid": p["sid"]})
        c("report_open_items", req={"book_sid": b, "as_of": Y + 364 * D, "partner_sid": p["sid"]})


def demo(c):
    for b in c("book_list_full"):
        years_ = [y for y in c("fiscal_year_list_full") if y["book_sid"] == b["sid"]]
        for y in years_:
            for r in ({"from": y["start"], "to": y["end"]}, {"to": y["end"]}, {"from": y["start"] + 45 * D, "to": y["start"] + 200 * D}):
                for m in ("trial_balance", "balance_sheet", "profit_loss", "ledger", "monthly", "cash_flow", "budget_vs_actual"):
                    c("report_" + m, req={"book_sid": b["sid"], **r})
            for day in (30, 120, 300):
                c("report_open_items", req={"book_sid": b["sid"], "as_of": y["start"] + day * D})
                c("report_runway", req={"book_sid": b["sid"], "as_of": y["start"] + day * D})
    for r in c("tax_return_list_full"):
        c("tax_return_compute", sid=r["sid"])
    for e in c("journal_entry_list_full"):
        c("entry_check", entry=e)
