import time

DAY, OLD = 86400, 1700000000
# One time for both services.
NOW = int(time.time())


def eur(units, code="eur"):
    return [code, round(units * 1000000)]


def rates(c):
    """Euro is the base, dollar has three rates, and franc none that counts."""
    c("currency_set", data={"code": "EUR", "name": "Euro", "base": True})
    usd = c("currency_set", data={"code": "USD", "name": "Dollar"})
    chf = c("currency_set", data={"code": "CHF", "name": "Franc"})
    for rate, date in ((1100000, OLD), (1250000, OLD + 100 * DAY), (1050000, OLD - 100 * DAY)):
        c("exchange_rate_set", data={"currency_sid": usd, "rate_micro": rate, "date": date})
    c("exchange_rate_set", data={"currency_sid": chf, "rate_micro": 0, "date": OLD})


def steps(c):
    c("capital_ping")
    c("fx_convert", req={"amount": eur(10), "to": ""})
    c("fx_convert", req={"amount": eur(10), "to": "usd"})
    rates(c)
    for amount, to in ((eur(10), "USD"), (eur(10, "usd"), ""), (eur(7.7777777, "usd"), " eur "), (eur(1, "chf"), ""), (eur(1), " CHF "), (eur(1, "chf"), "CHF"), (["eur", 9000000000000000000], "usd")):
        c("fx_convert", req={"amount": amount, "to": to})
    for date in (OLD - 200 * DAY, OLD - DAY, OLD, OLD + 100 * DAY):
        c("fx_convert", req={"amount": eur(33.333333), "to": "usd", "date": date})

    ann = c("person_save", data={"name": "Ann"})
    bob = c("person_save", data={"name": "Bob"})
    corp = c("company_set", data={"name": "Example Robotics", "types": ["portfolio"]})
    fund = c("company_set", data={"name": "A Fund", "types": ["investor"]})
    other = c("company_set", data={"name": "Zed Works", "types": ["portfolio"]})

    def instrument(name, kind, issuer=corp, **more):
        return c("instrument_set", data={"name": name, "kind": kind, "issuer_sid": issuer, "state": "active", "currency": "EUR", **more})

    def contract(name, instrument_sid, amount, **more):
        return c("contract_set", data={"name": name, "contract_type": "x", "instrument_sid": instrument_sid, "state": "active", "amount": amount, **more})

    def pay(contract_sid, kind, amount, flow="to_issuer", date=OLD, **more):
        return c("transaction_set", data={"contract_sid": contract_sid, "kind": kind, "flow": flow, "amount": amount, "date": date, **more})

    common = instrument("Common", "equity", price_per_unit=eur(1))
    founder = contract("Founder shares", common, eur(0), holder_person_sid=ann, units=1000000.0)
    contract("Draft shares", common, eur(5), holder_person_sid=ann, units=77.0, state="draft")
    contract("Ended shares", common, eur(5), holder_person_sid=ann, units=78.0, state="terminated")
    options = instrument("Pool", "options")
    contract("Options", options, eur(3, "chf"), holder_person_sid=bob, units=250000.5)
    loan = instrument("Loan", "loan", interest_pct=0.001, maturity=NOW + 20 * DAY)
    lent = contract("Fund loan", loan, eur(1000, "usd"), holder_company_sid=fund, ends_at=NOW + 5 * DAY)
    pay(lent, "investment", eur(600, "usd"), date=OLD + DAY)
    pay(lent, "investment", eur(100), date=OLD)
    pay(lent, "investment", eur(9, "chf"))
    pay(lent, "repayment", eur(50, "usd"), "to_holder")
    pay(lent, "repayment", eur(4, "chf"), "to_holder")
    pay(lent, "interest", eur(0.001), "to_holder")
    pay(lent, "fee", eur(2), "to_holder")
    pay(lent, "writeoff", eur(20, "usd"), "to_holder")
    pay(founder, "dividend", eur(12), "to_holder")
    zed = instrument("Zed stock", "equity", other)
    held = contract("Zed holding", zed, eur(50), holder_company_sid=fund, units=5.0)
    pay(held, "investment", eur(50))
    pay(held, "exit", eur(75), "to_holder")
    nda = c("contract_set", data={"name": "NDA", "contract_type": "nda", "amount": eur(0), "holder_company_sid": fund, "ends_at": NOW + 40 * DAY})
    free = contract("Under nobody", instrument("Orphan", "loan", "", state="open", maturity=NOW + 3 * DAY), eur(8), holder_company_sid=fund)
    instrument("Late", "loan", maturity=NOW - DAY)
    instrument("Repaid", "loan", maturity=NOW + DAY, state="repaid")

    for company in (corp, other, fund, "zzzz", ""):
        c("cap_table", company_sid=company)
    for sid in (founder, lent, held, nda, free, "zzzz", "", "no sid"):
        c("contract_balance", contract_sid=sid)
    for kind, sid in (("company", fund), ("person", ann), ("person", bob), ("person", ""), ("deal", fund), ("company", "zzzz")):
        c("portfolio_positions", holder={"kind": kind, "sid": sid})
    for days in (0, 4, 90):
        c("instrument_maturing", req={"days": days})
    c("instrument_maturing", req={})
    for mine in ("contract_list_mine", "instrument_list_mine", "contract_version_list_mine"):
        c(mine)

    versions(c, nda, ann, bob)
    convert(c, instrument, contract, pay, ann, bob, corp, fund, other)
    bank(c, contract, pay, common, ann)


def versions(c, nda, ann, bob):
    def add(contract, title, **more):
        return c("contract_version_add", req={"contract_sid": contract, "title": title, **more})

    add(nda, "  ")
    add("zzzz", "First")
    first = add(nda, "First", summary="s", terms="t", signers=[ann, " ", bob], value=eur(5), effective_date=OLD)
    c("contract_get", sid=nda)
    c("contract_version_sign", sid=first["sid"])
    c("contract_version_sign", sid="zzzz")
    second = add(nda, "Second", value=eur(9, "usd"))
    c("contract_get", sid=nda)
    add(nda, "Third")
    add(nda, "With a paper that is not there", document_sid="zzzz")
    c("contract_version_get", sid=second["sid"])
    c("contract_version_list_full")
    c("contract_get", sid=nda)
    c("contract_version_set", data=second)
    c("contract_version_delete", sid=second["sid"])


def convert(c, instrument, contract, pay, ann, bob, corp, fund, other):
    def safe(name, issuer=corp, **more):
        s = instrument(name, "safe", issuer, **more)
        a = contract(name + " of Ann", s, eur(100000), holder_person_sid=ann, signer_sids=[ann])
        pay(a, "investment", eur(100000))
        pay(a, "investment", eur(5, "usd"))
        contract(name + " of the fund", s, eur(7), holder_company_sid=fund)
        contract(name + " draft", s, eur(7), holder_company_sid=fund, state="draft")
        return s

    empty = c("company_set", data={"name": "No shares yet", "types": ["portfolio"]})
    made = [
        safe("Cap and discount", valuation_cap=eur(1000000), discount_pct=20.0, price_per_unit=eur(2)),
        safe("Discount", discount_pct=12.5, price_per_unit=eur(2)),
        safe("High cap", valuation_cap=eur(90000000), discount_pct=20.0, price_per_unit=eur(2)),
        safe("Only a cap", valuation_cap=eur(1000000)),
        safe("Nothing"),
        safe("Cap without shares", empty, valuation_cap=eur(1000000)),
        safe("Cap in dollar", valuation_cap=eur(1000000, "usd"), price_per_unit=eur(2)),
        safe("Price in dollar", price_per_unit=eur(2, "usd")),
        safe("All off", discount_pct=100.0, price_per_unit=eur(2)),
    ]
    for s in made:
        c("instrument_convert", instrument_sid=s)
        c("instrument_get", sid=s)
    c("instrument_convert", instrument_sid=made[0])
    c("instrument_convert", instrument_sid=instrument("A loan", "loan"))
    c("instrument_convert", instrument_sid="zzzz")
    c("instrument_convert", instrument_sid=instrument("A note", "convertible"))
    for table in ("instrument", "contract", "transaction"):
        c(table + "_list_full")
    c("cap_table", company_sid=corp)


CSV = '''Statement for somebody

Date;Amount;Currency;Description;Name;IBAN
20/01/2026;-5000,00;EUR;test_ref 1;"test; ""party""";BE01
2026-01-21;1.234,56;;pay REF-77 now;Someone;
20260122;42;eur;for the Bank Contract;;
23.01.2026;8;eur;nothing;;
24.01.2026;-8;eur;nothing;;
25.01.2026;+9,1234567-;usd;;x
31.02.2026;1;eur;no such day;;
01/02/1969;1;eur;too early;;
1/2/2107;1;eur;too late;;
no date;1;eur
26.01.2026;abc;eur
27.01.2026;99999999999999999999,5;eur;too long
28.01.2026;9999999999999999;eur;does not fit
29.01.2026
'''

CAMT = """<?xml version="1.0"?><!-- a > b --><n:Document><n:Stmt><n:Acct><n:Id><n:IBAN> BE00TEST </n:IBAN></n:Id></n:Acct>
<n:Ntry><n:NtryRef>E1</n:NtryRef><n:Amt Ccy="EUR">250.00</n:Amt><n:CdtDbtInd>CRDT</n:CdtDbtInd><n:BookgDt><n:Dt>2026-01-20</n:Dt></n:BookgDt>
<n:RltdPties><n:Dbtr><n:Nm>test_payer</n:Nm></n:Dbtr><n:DbtrAcct><n:Id><n:IBAN>NL01</n:IBAN></n:Id></n:DbtrAcct></n:RltdPties><n:RmtInf><n:Ustrd>invoice 7</n:Ustrd></n:RmtInf></n:Ntry>
<Ntry><AcctSvcrRef>S2</AcctSvcrRef><Amt Ccy='USD'>-3.5</Amt><CdtDbtInd>DBIT</CdtDbtInd><BookgDt><DtTm>2026-01-21T10:00:00</DtTm></BookgDt>
<RltdPties><Dbtr><Nm>us</Nm></Dbtr><Cdtr><Pty><Nm>them</Nm></Pty></Cdtr></RltdPties></Ntry>
<Ntry><Amt>1</Amt><ValDt><Dt>2026-01-22</Dt></ValDt></Ntry>
<Ntry><NtryRef>R4</NtryRef><Amt Ccy=EUR>2</Amt></Ntry>
<Ntry><Amt Ccy="EUR"/></Ntry><Ntry/><Ntry><Amt Ccy="EUR">7</Amt>"""


def bank(c, contract, pay, common, ann):
    def match(content, format="csv"):
        c("bank_match", req={"format": format, "content": content})

    jan = 1768867200
    named = contract("Bank contract", common, eur(1), holder_person_sid=ann)
    contract("Of eight", common, eur(8), holder_person_sid=ann, state="signed")
    contract("abc", common, eur(8), holder_person_sid=ann)
    near = pay(named, "fee", eur(5000), date=jan + 7 * DAY)
    pay(named, "fee", eur(5000), "to_holder", jan)
    pay(named, "fee", eur(5000), date=jan + 8 * DAY)
    pay(named, "fee", eur(1234.56), date=OLD, reference=" ref-77 ")
    # The contract has no amounts below zero: one line that was paid out, and all is refused.
    match(CSV)
    match("a,date,amount\nx,2026-01-20,1\nx,2026-01-20,2-\n")
    match(CAMT, "camt053")
    received = CSV.replace(";-", ";").replace("7-;", "7;")
    match(received)
    match(received.replace("\n", "\r\n"))
    match(received.replace(";", "\t"))
    match("date,amount\n2026-01-20,5000\n2026-01-20,5000\n2026-01-28,5000\n")
    match("Datum,Credit,Debit,Name\n2026-01-20,42,,the bank contract\n2026-01-20,0,0,z\n2026-01-20,,,z\n2026-01-20,-7,3,z\n")
    match("Datum,Credit,Debit,Name\n2026-01-20,0,7,z\n")
    match("date,amount,currency\n2026-01-20,1,Dollars\n")
    match("date,amount,currency\n2026-01-20,1,U$\n")
    match("DATUM;IN;OUT;WÄHRUNG;MEDEDELING\n2026-01-20;3;;USD;é\n")
    match("Value date;Date;Amount\n2026-01-20;2026-01-21;4\n")
    match("date;amount\n2026-01-20;1.234\n2026-01-20;1.234.567\n2026-01-20;1,234\n2026-01-20;1,234,567\n2026-01-20;1.2.3\n2026-01-20;.5\n2026-01-20;-\n2026-01-20;EUR 12.50\n")
    for nothing in ("", "a;b\n1;2\n", "date only\n2026-01-20\n", "x\n" * 21 + "date;amount\n2026-01-20;1\n"):
        match(nothing)
    match(CAMT.replace("DBIT", "CRDT"), "camt053")
    match("<Ntry", "camt053")
    match("<a></a>", "camt053")
    c("transaction_confirm", transaction_sid=near)
    c("transaction_confirm", transaction_sid=near)
    c("transaction_confirm", transaction_sid="zzzz")
    # From the bank itself, on both sides.
    c("rate_fetch")
    c("rate_fetch")
    c("exchange_rate_list_full")


def demo(c):
    for company in c("company_list_full"):
        c("cap_table", company_sid=company["sid"])
        c("portfolio_positions", holder={"kind": "company", "sid": company["sid"]})
    for person in c("person_list_full"):
        c("portfolio_positions", holder={"kind": "person", "sid": person["sid"]})
    for contract in c("contract_list_full"):
        c("contract_balance", contract_sid=contract["sid"])
    for days in (1, 90, 5000):
        c("instrument_maturing", req={"days": days})
    for to in ("", "usd", "gbp", "xyz"):
        c("fx_convert", req={"amount": eur(1234.567891), "to": to})
        c("fx_convert", req={"amount": eur(1234.567891, "usd"), "to": to, "date": OLD})
    c("contract_list_mine")
    c("bank_match", req={"format": "csv", "content": CSV.replace(";-", ";").replace("7-;", "7;")})
