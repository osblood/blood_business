OLD = 1700000000


def eur(units, code="eur"):
    return [code, round(units * 1000000)]


def steps(c):
    c("finance_ping")
    ann = c("person_save", data={"name": "Ann"})
    corp = c("company_set", data={"name": "Customer", "types": ["customer"]})

    def holder(name, shares=0, **more):
        return c("shareholder_save", holder={"name": name, "holder_type": "founder", "person_sid": ann, "share_class": "common", "shares": shares, "invested": eur(0), "since": OLD, **more})

    def issue(sid, kind, shares, date=OLD, **more):
        return c("share_issue", req={"shareholder_sid": sid, "kind": kind, "share_class": "common", "shares": shares, "price_per_share": eur(0.5), "date": date, **more})

    holder("  ")
    holder("Angel", 5000)
    angel = holder("Angel")
    sid = angel["sid"]
    issue(sid, "founding", 1000, notes="first")
    issue(sid, "founding", 0)
    issue(sid, "founding", -5)
    issue(sid, "transfer_out", 5)
    issue(sid, "cancellation", -1001)
    issue(sid, "transfer_out", -400, OLD - 5)
    issue("zzzz", "founding", 1)
    c("shareholder_save", holder={**angel, "name": "Angel BV"})
    c("shareholder_save", holder={**angel, "name": "Angel BV", "shares": 600})
    c("shareholder_save", holder={**angel, "sid": "zzzz"})
    c("shareholder_save", holder={**angel, "sid": "", "name": "Blank sid"})
    c("shareholder_save", holder={**angel, "name": "Angel", "shares": 600, "person_sid": "zzzz"})
    c("shareholder_remove", sid=sid)
    issue(sid, "cancellation", -600)
    c("shareholder_remove", sid=sid)
    mistake = holder("Mistake")["sid"]
    c("shareholder_remove", sid=mistake)
    c("shareholder_remove", sid=mistake)
    c("shareholder_list_full")
    c("share_issuance_list_full")
    c("shareholder_list_mine")
    c("share_issuance_list_mine")
    c("shareholder_set", data=angel)
    c("shareholder_delete", sid=sid)
    invoices(c, corp, ann)


def invoices(c, corp, ann):
    def invoice(number, **more):
        line = {"description": "Work", "quantity": 2.5, "unit_price": eur(40), "amount": eur(100), "tax_pct": 21.0}
        return {"number": number, "kind": "sales", "status": "sent", "company_sid": corp, "issue_date": OLD, "due_date": OLD + 86400,
                "lines": [line], "subtotal": eur(100), "tax": eur(21), "total": eur(121), "paid": eur(0), **more}

    def save(**more):
        return c("invoice_save", invoice=more)

    first = save(**invoice("INV-1", book_sid="0001", journal_entry_sid="0002", payment_entry_sids=["0003"]))
    save(**invoice(" INV-1 "))
    save(**invoice("inv-1"))
    save(**invoice(" INV-2 "))
    save(**invoice("INV-2"))
    save(**invoice(""))
    save(**invoice("  "))
    save(**invoice("INV-3", company_sid="zzzz"))
    save(**invoice("INV-4", sid=" "))
    c("invoice_list_full")
    # From here on the ledger is asked.
    save(**invoice("INV-5", sid="zzzz"))
    save(**{**first, "notes": "changed", "book_sid": "0009"})
    save(**{**first, "number": "inv-1"})
    save(**{**first, "number": " INV-1"})
    c("invoice_cancel", req={"sid": first["sid"], "date": OLD, "reason": "x"})
    c("invoice_payment_record", req={"sid": first["sid"], "amount": eur(1), "date": OLD})
    c("invoice_post", req={"sid": first["sid"], "book_sid": "zzzz"})
    c("invoice_post", req={"sid": "zzzz", "book_sid": "zzzz"})
    gone = save(**invoice("INV-6"))["sid"]
    c("invoice_remove", sid=gone)
    c("invoice_remove", sid=gone)
    c("invoice_remove", sid="no sid")
    c("invoice_list_full")
    booked(c, invoice, save, ann)


def booked(c, invoice, save, ann):
    """An invoice that is in the ledger keeps what was booked."""
    book = c("book_set", data={"name": "Main", "legal_name": "Main", "country": "BE", "framework": "be_gaap", "currency": "eur", "tax_filing": "monthly", "fy_start_month": 1, "status": "active", "accounts": {}})
    c("book_setup", req={"book_sid": book, "template": "be_pcmn"})
    c("fiscal_year_open", req={"book_sid": book, "name": "FY2023", "start": 1672531200, "months": 12})
    i = save(**invoice("INV-7"))
    done = c("invoice_post", req={"sid": i["sid"], "book_sid": book})
    if not done:
        return
    save(**{**done, "status": "overdue", "notes": "late", "person_sid": ann})
    save(**{**done, "status": "paid"})
    save(**{**done, "status": "sent", "total": eur(5), "number": "INV-8", "due_date": OLD, "lines": []})
    save(**{**done, "status": "sent", "book_sid": None, "journal_entry_sid": None, "payment_entry_sids": None})
    save(**{**done, "status": "sent", "paid_date": OLD, "cost_center_sid": "zzzz"})
    c("invoice_remove", sid=i["sid"])
    c("invoice_payment_record", req={"sid": i["sid"], "amount": eur(21), "date": OLD + 86400, "reference": "R1"})
    c("invoice_get", sid=i["sid"])
    save(**{**c("invoice_get", sid=i["sid"]), "status": "sent"})
    c("invoice_payment_record", req={"sid": i["sid"], "amount": eur(100), "date": OLD + 86400, "reference": "R2"})
    c("invoice_cancel", req={"sid": i["sid"], "date": OLD + 86400, "reason": "x"})
    j = save(**invoice("INV-9"))
    c("invoice_post", req={"sid": j["sid"], "book_sid": book})
    c("invoice_cancel", req={"sid": j["sid"], "date": OLD + 86400, "reason": "wrong"})


def demo(c):
    c("shareholder_list_mine")
    c("share_issuance_list_mine")
    for holder in c("shareholder_list_full"):
        c("shareholder_save", holder=holder)
        c("shareholder_remove", sid=holder["sid"])
    for invoice in c("invoice_list_full"):
        c("invoice_save", invoice=invoice)
        c("invoice_save", invoice={**invoice, "notes": "n", "sid": None})
    c("share_issuance_list_full")
