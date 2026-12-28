import time

OLD = 1700000000
DAY = 86400
TODAY = int(time.time()) // DAY * DAY  # both services get the same dates


def run_req(book="", currency="eur", start=OLD, end=OLD + 30 * DAY, pay=OLD + 28 * DAY):
    return {"period_start": start, "period_end": end, "pay_date": pay, "book_sid": book, "currency": currency}


def steps(c):
    now = TODAY
    c("hr_ping")
    ann = c("person_save", data={"name": "Ann", "pubkey": "aa11"})
    bob = c("person_save", data={"name": "Bob"})
    eve = c("person_save", data={"name": "Eve"})
    for mine in ("employee", "share_grant", "compensation", "payslip", "expense_claim"):
        c(f"{mine}_list_mine")
    c("share_grant_status_mine")

    team = c("department_set", data={"name": "Engineering"})
    c("office_set", data={"name": "HQ", "opened_date": OLD})
    c("cost_center_set", data={"code": "CC", "name": "Engineering", "department_sid": team, "monthly_budget": ["eur", 5000000]})
    job = c("opening_set", data={"title": "Engineer", "department_sid": team, "status": "open", "salary_min": ["eur", 1], "salary_max": ["eur", 2], "opened_date": OLD})
    c("candidate_set", data={"name": "Cid", "opening_sid": job, "stage": "applied", "expected_salary": ["eur", 0]})

    def person(who, no, **more):
        return {"person_sid": who, "employee_no": no, "position": "Engineer", "employment_type": "fulltime", "status": "active", "start_date": OLD, "salary": ["eur", 5000000000], "salary_period": "monthly", "fte": 1.0, **more}

    # An empty company still has a pay run.
    c("pay_run_draft", req=run_req(currency=" U1 "))
    c("employee_save", data=person("", "E-0"))
    c("employee_save", data=person(" ", "E-0"))
    c("employee_save", data=person("zzzz", "E-0"))
    c("employee_save", data=person(ann, "E-0", sid="zzzz"))
    c("employee_save", data=person(ann, "E-0", sid=" "))
    c("employee_save", data=person(ann, "E-0", sid=""))
    a = c("employee_save", data=person(ann, "E-1", department_sid=team))
    b = c("employee_save", data=person(bob, "E-2", salary=["eur", 60000000007], salary_period="yearly"))
    k = c("employee_save", data=person(eve, "C-1", employment_type="contractor", salary=["usd", 0], rate=["usd", 100000000], rate_unit="hour"))
    gone = c("employee_save", data=person(eve, "E-9", status="offboarded", salary=["chf", 1]))
    c("compensation_change_list_full")
    c("employee_save", data={**(a or {}), "position": "Lead"})
    c("employee_save", data={**(a or {}), "salary": ["eur", 1]})
    c("employee_save", data={**(a or {}), "salary": ["EUR", 5000000000]})
    c("employee_save", data={**(a or {}), "salary": ["eur", 1], "salary_period": "yearly", "rate": ["eur", 1], "rate_unit": "day", "fte": 0.5})
    c("employee_save", data={**(k or {}), "rate": None})
    c("employee_set", data=a)
    c("share_grant_set", data={"employee_sid": a and a["sid"], "kind": "options", "quantity": 4800, "strike": ["eur", 100000], "granted_date": OLD, "vest_years": 4, "cliff_months": 12})
    c("time_off_set", data={"employee_sid": a and a["sid"], "kind": "vacation", "from_date": OLD, "to_date": OLD + DAY, "days": 1.5, "status": "requested"})
    c("department_set", data={"name": "Sales", "lead_sid": "zzzz"})

    def pay(who, date, salary, **more):
        return {"employee_sid": who and who["sid"], "effective_date": date, "salary": ["eur", salary], "salary_period": "monthly", "fte": 1.0, "reason": "review", **more}

    c("compensation_record", req=pay({"sid": "zzzz"}, OLD, 1))
    c("compensation_record", req=pay({"sid": ""}, OLD, 1))
    c("compensation_record", req=pay(a, OLD, 1, change_request_sid="zzzz"))
    c("compensation_record", req=pay(a, now - 100 * DAY, 5500000000, change_request_sid="  "))
    c("employee_get", sid=a and a["sid"])
    # Two of one date: the later one counts. An older date changes nothing, nor does one to come.
    c("compensation_record", req=pay(a, now - 100 * DAY, 5600000000))
    c("employee_get", sid=a and a["sid"])
    c("compensation_record", req=pay(a, now - 200 * DAY, 4000000000))
    c("compensation_record", req=pay(a, now + 200 * DAY, 9000000000))
    c("employee_get", sid=a and a["sid"])
    c("compensation_record", req=pay(k, now - DAY, 0, rate=["eur", 90000000], rate_unit="day", fte=0.6, salary_period="yearly"))
    c("employee_get", sid=k and k["sid"])
    c("employee_save", data=a)
    c("compensation_change_list_full")
    c("compensation_change_delete", sid="0001")

    c("pay_run_draft", req=run_req(start=OLD, end=OLD - 1))
    c("pay_run_draft", req=run_req(currency="usd"))
    c("pay_run_draft", req=run_req(start=OLD, end=OLD))
    r = c("pay_run_draft", req=run_req(currency=" EUR "))
    run = r and r["sid"]
    slips = [s for s in c("payslip_list_full") or [] if s["pay_run_sid"] == run]
    c("pay_run_mark_paid", sid=run)
    c("payslip_save", data={**slips[0], "pay_run_sid": "zzzz"})
    c("payslip_save", data={**slips[0], "pay_run_sid": "zzzz", "sid": None})
    c("payslip_save", data={**slips[0], "sid": "zzzz"})
    earned = slips[0]["lines"]

    def line(kind, amount, currency="eur"):
        return {"kind": kind, "label": kind, "amount": [currency, amount]}

    c("payslip_save", data={**slips[0], "lines": earned + [line("deduction", 1, "usd")]})
    c("payslip_save", data={**slips[0], "lines": earned + [line("deduction", 5600000001)]})
    c("payslip_save", data={**slips[0], "net": ["eur", 7], "lines": earned + [line("deduction", 1000000000), line("employer_contribution", 900000000), line("reimbursement", 120000000, "EUR")]})
    c("pay_run_get", sid=run)
    c("payslip_save", data={**slips[0], "sid": None, "employee_sid": b and b["sid"], "person_sid": bob, "lines": []})
    c("payslip_save", data={**slips[0], "sid": None, "employee_sid": "zzzz"})
    c("payslip_set", data=slips[0])
    for bank in (" 0009 ", " "):
        c("pay_run_bank_set", req={"sid": run, "bank_account_sid": bank})
    c("pay_run_bank_set", req={"sid": "zzzz", "bank_account_sid": ""})
    c("pay_run_approve", sid="zzzz")
    c("pay_run_approve", sid=run)
    c("pay_run_approve", sid=run)
    c("payslip_save", data=slips[0])
    c("pay_run_bank_set", req={"sid": run, "bank_account_sid": "0009"})
    c("pay_run_mark_paid", sid="zzzz")
    c("pay_run_mark_paid", sid=run)
    c("pay_run_mark_paid", sid=run)
    c("pay_run_bank_set", req={"sid": run, "bank_account_sid": ""})
    c("pay_run_cancel", req={"sid": run, "date": OLD, "reason": "late"})
    c("pay_run_cancel", req={"sid": "zzzz", "date": OLD, "reason": "late"})
    for approved in (False, True):
        d = c("pay_run_draft", req=run_req())
        if approved:
            c("pay_run_approve", sid=d and d["sid"])
        for reason in ("wrong", "again"):
            c("pay_run_cancel", req={"sid": d and d["sid"], "date": OLD, "reason": reason})
        c("pay_run_approve", sid=d and d["sid"])
    c("pay_run_delete", sid=run)

    # This Hero is no person, so it cannot file a claim: those are in `demo`.
    c("expense_claim_submit", req={"date": OLD, "amount": ["eur", 1], "description": "Train"})
    c("expense_claim_decide", req={"sid": "zzzz", "approve": True})
    c("expense_claim_receipt_set", req={"sid": "zzzz", "receipt_sid": ""})
    # A run with a book: the ledger books it, and says what it misses.
    d = c("pay_run_draft", req=run_req(book="zzzz"))
    c("pay_run_approve", sid=d and d["sid"])
    c("employee_list_full")
    c("pay_run_list_full")
    c("payslip_list_full")
    c("employee_delete", sid=gone and gone["sid"])
    c("employee_delete", sid=a and a["sid"])

    # No amount has a currency that is no code. With nobody on the payroll, a run gets that far too.
    for x in c("employee_list_full") or []:
        c("employee_save", data={**x, "status": "offboarded"})
    for currency in ("", "euros1", "e-r", "é"):
        c("pay_run_draft", req=run_req(currency=currency))
        c("cost_center_set", data={"code": "C2", "name": "Bad", "monthly_budget": [currency, 5]})


def demo(c):
    for kind in ("employee", "department", "office", "cost_center", "opening", "candidate", "time_off", "share_grant", "compensation_change", "pay_run", "payslip", "expense_claim"):
        for row in c(f"{kind}_list_full") or []:
            c(f"{kind}_get", sid=row["sid"])
    employees = c("employee_list_full") or []
    people = {e["sid"]: e["person_sid"] for e in employees}
    requests = c("change_request_list_full") or []
    for r in requests:
        for e in employees[:2]:
            c("compensation_record", req={"employee_sid": e["sid"], "effective_date": OLD, "salary": e["salary"], "salary_period": e["salary_period"], "fte": e["fte"], "reason": "asked", "change_request_sid": r["sid"]})
    for r in requests:
        if r["status"] == "pending":
            c("change_request_decide", req={"sid": r["sid"], "approve": True})
            for sid in [s for s, p in people.items() if p == r["for_person_sid"]][:1] + employees[-1:]:
                sid = sid if isinstance(sid, str) else sid["sid"]
                c("compensation_record", req={"employee_sid": sid, "effective_date": OLD, "salary": ["eur", 1000000], "salary_period": "monthly", "fte": 1.0, "change_request_sid": r["sid"]})
    for e in employees[:3]:
        c("employee_save", data={**e, "position": "Other"})

    claims = c("expense_claim_list_full") or []
    other = c("attachment_upload", req={"kind": "person", "record_sid": employees[0]["person_sid"], "name": "cv.txt", "mime": "text/plain", "content_base64": "aGk="})
    for x in claims:
        c("expense_claim_receipt_set", req={"sid": x["sid"], "receipt_sid": other and other["sid"]})
        file = c("attachment_upload", req={"kind": "expense_claim", "record_sid": x["sid"], "name": "bill.txt", "mime": "text/plain", "content_base64": "aGk="})
        for receipt in (f" {file and file['sid']} ", "zzzz", ""):
            c("expense_claim_receipt_set", req={"sid": x["sid"], "receipt_sid": receipt})
        if claims[0] is not x:
            c("expense_claim_receipt_set", req={"sid": claims[0]["sid"], "receipt_sid": file and file["sid"]})
        c("expense_claim_decide", req={"sid": x["sid"], "approve": x is not claims[-1], "note": "ok"})
        c("expense_claim_decide", req={"sid": x["sid"], "approve": False})
    c("expense_claim_list_full")

    for r in c("pay_run_list_full") or []:
        c("pay_run_bank_set", req={"sid": r["sid"], "bank_account_sid": ""})
        c("pay_run_mark_paid", sid=r["sid"])
    for currency in ("eur", "usd"):
        for paid in (False, True):
            r = c("pay_run_draft", req=run_req(currency=currency))
            if not r:
                continue
            c("pay_run_approve", sid=r and r["sid"])
            c("pay_run_mark_paid" if paid else "pay_run_cancel", **({"sid": r and r["sid"]} if paid else {"req": {"sid": r and r["sid"], "date": OLD, "reason": "try"}}))
    books = c("book_list_full") or []
    for book in books[:2]:
        for end in ("paid", "cancelled"):
            r = c("pay_run_draft", req=run_req(book=book["sid"], start=TODAY - 30 * DAY, end=TODAY, pay=TODAY))
            if not r:
                continue
            c("pay_run_approve", sid=r["sid"])
            if end == "paid":
                c("pay_run_mark_paid", sid=r["sid"])
            c("pay_run_cancel", req={"sid": r["sid"], "date": TODAY, "reason": "try"})
    c("journal_entry_list_full")
    c("payslip_list_full")
    c("expense_claim_list_full")
    c("pay_run_list_full")
