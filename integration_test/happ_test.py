#!/usr/bin/env python3
"""The happ loses nothing: a record of each kind with every field filled is opened in its form, saved without a change,
and must be what it was. The same from the pages with a form of their own. Then what people do with them: a deal is lost
and another won, a link goes, a file is kept, and a calendar is changed by hand, written to a file and read back.
On the real service of this Hero, in windows that are not on the screen.

    happ_test.py [--hnav PROGRAM] [--pictures FOLDER] [KIND | new | customer | money | lines | statement | columns | late | leave | yen | both | begun | inside | link | guard | pay | won | unlink | upload | days]...

What it makes has a name that starts with test_ and is taken away again, also when something fails. `employee` and `pay`
only run when they are named: a new employee leaves a line in the history of pay, which no method takes away.
"""
import argparse, json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAPP = f"{ROOT}/services/hero_business/happs2/business"
NAVIGATOR = os.environ.get("BLOOD_NAVIGATOR") or os.path.expanduser("~/hero/code/blood_navigator")
sys.path.insert(0, f"{NAVIGATOR}/examples/test")
from tour_test import Router, Ui

SERVICE = os.environ.get("BUSINESS_SERVICE") or "blood_business"
# A new employee leaves a line in the history of pay that no method takes away: only done when it is named.
LEAVES = ("employee", "pay")


class Refused(Exception): pass


def http(verb, path, body=None):
    c = Router("local")
    c.request(verb, f"/local/{SERVICE}/api/{path}", body and json.dumps(body), {"Content-Type": "application/json"})
    return json.loads(c.getresponse().read())


def ask(domain, method, **params):
    got = http("POST", f"{domain}/rpc", {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    if "error" in got: raise Refused(f"{method}: {got['error']['message']}")
    return got["result"]


def kinds():
    """The table of the happ itself: a kind that is missing there is not tested, and `main` says so."""
    out = {}
    for line in open(f"{HAPP}/widgets/kinds.hview"):
        if line.startswith("    {w="): k = dict(re.findall(r'(\w+)="([^"]*)"', line)); k["full"] = "full=true" in line; out[k["w"]] = k
    return out


def refs(): return {(x[0], x[1]): x[2] for x in re.findall(r'\{on="(\w+)", f="(\w+)", to="(\w+)"', open(f"{HAPP}/widgets/kinds.hview").read())}


class Maker:
    """Makes records with every field filled, and what they need."""

    def __init__(self):
        self.kinds, self.refs, self.specs, self.made, self.busy = kinds(), refs(), {}, [], []
        self.by_type = {k["t"]: w for w, k in self.kinds.items()}

    def spec(self, d):
        if d not in self.specs: self.specs[d] = http("GET", f"{d}/openrpc.json")
        return self.specs[d]["components"]["schemas"]

    def value(self, d, p, name, need):
        q = self.spec(d)[p["$ref"].split("/")[-1]] if "$ref" in p else p
        # Also a field whose name alone says the kind, as the table of the happ has it.
        w = self.by_type[p["x-ref"]] if "x-ref" in p else self.refs.get((self.busy[-1], name), "") if q.get("type") == "string" else ""
        if w: return "" if w in self.busy or not self.kinds[w]["full"] or w == "payslip" or not (need or len(self.busy) < 2) else self.sid(w)
        if "enum" in q: return q["enum"][-1] if name not in FIRST else q["enum"][0]
        if q.get("format") == "otime": return 1781532000
        if "prefixItems" in q: return ["usd", 1234560000]
        t = q.get("type")
        if t == "array":
            one = self.value(d, q["items"], name, need)
            return [] if one == "" else [one]
        if t == "object": return self.whole(d, q) if "properties" in q else {}
        if t == "boolean": return True
        if t == "integer": return 7
        if t == "number": return 1.5
        if name.endswith(("_sid", "_sids")): return ""
        return f"test_{name}"[:int(q.get("maxLength", 40))]

    def whole(self, d, q, top=False):
        out = {n: self.value(d, p, n, n in q.get("required", [])) for n, p in q["properties"].items() if not top or n not in ("sid", "created_at", "updated_at")}
        return out if top else {n: "test" if n == "sid" else v for n, v in out.items()}

    def sid(self, w):
        if w in LEAVES:
            for s in ask("hr", "employee_list"): return s
        for k, s in self.made:
            if k == w: return s
        return self.make(w)

    def make(self, w):
        k = self.kinds[w]
        self.busy.append(w)
        try:
            r = self.whole(k["d"], self.spec(k["d"])[k["t"]], True)
            r.update(FIT.get(w, {}))
            got = ask(k["d"], k["make"], **{k["arg"]: {n: v for n, v in r.items() if v is not None}})
            sid = got["sid"] if isinstance(got, dict) else got
            self.made.append((w, sid))
            return sid
        finally: self.busy.pop()

    def clean(self):
        for w, s in reversed(self.made):
            try: ask(self.kinds[w]["d"], self.kinds[w]["drop"], sid=s)
            except Refused as e: print("left behind:", w, s, e)


# The pages with a form over them.
PAGES = {"company": "company?sid=", "person": "person?sid=", "product": "product?sid=", "quote": "quote?sid=", "deal": "opportunity?sid=", "contract": "contract?sid=", "instrument": "instrument?sid=", "employee": "employee?sid=", "department": "department?sid="}
# A choice that only goes with its first value.
FIRST = ("status", "state", "stage")
# What the rules of the service want of a field.
FIT = {"shareholder": {"shares": 0}, "event": {"is_all_day": False, "end_time": 1781712000, "recurrence_id": None, "recurrence_parent_sid": "", "rrule": "FREQ=WEEKLY", "timezone": "Europe/Brussels"}}


def stored(k, sid): r = ask(k["d"], k["w"] + "_get", sid=sid); r.pop("updated_at", None); return r


def until(ui, text, seconds=8):
    """`find`: the elements of a long page are not all told."""
    end = time.time() + seconds
    while f'"{text}"' not in ui("ui_elements", find=text):
        assert time.time() < end, f"`{text}` did not show: {ui('ui_elements', find='needed')[:200]}"
        time.sleep(0.1)


def press(ui, what, seconds=8):
    """A button whose text is `what`. Only one that is in sight can be pressed."""
    end = time.time() + seconds
    while True:
        m = re.search(rf'^(\w+)  button "{what}"  at', ui("ui_elements", find=what), re.M)
        if m: ui("ui_click", on=m[1]); return
        assert time.time() < end, f"no button `{what}`"
        time.sleep(0.1)


def press_off(ui, what):
    """A button that is there, and can not be pressed."""
    assert re.search(rf'^\w+  button "{what}"[^\n]*disabled', ui("ui_elements", find=what), re.M), f"`{what}` can be pressed: " + ui("ui_elements", find=what)[:200]


def differ(was, now): return {n: (was.get(n), now.get(n)) for n in {*was, *now} if was.get(n) != now.get(n)}


class Page:
    """A page of the happ, in a window that is not on the screen."""

    def __init__(self, ui, a, page): self.ui, self.a, self.page, self.window = ui, a, page, "test_happ_" + re.sub(r"\W.*", "", page)

    def __enter__(self): self.ui("ui_start", window=self.window, command=[self.a.hnav, "--app", HAPP, "--page", self.page, "--debug", self.window]); return self

    def __exit__(self, *_):
        if self.a.pictures: open(f"{self.a.pictures}/{re.sub(r'[^a-z_0-9]+', '_', self.page)}.png", "wb").write(self.ui.picture("ui_screenshot"))
        self.ui("ui_stop", window=self.window)


def keeps(ui, a, k, sid, page="", edit=False):
    was = stored(k, sid)
    with Page(ui, a, page or f"record?kind={k['w']}&sid={sid}"):
        if edit: press(ui, "Edit")
        until(ui, "Cancel")
        ui("ui_key", keys=["cmd+s"])
        until(ui, k["one"] + " saved")
    now = stored(k, sid)
    assert now == was, f"changed by a save: {differ(was, now)}"


def lost(ui, a, k, sid):
    ask("deals", "deal_move", req={"deal_sid": sid, "stage": "proposal", "note": ""})
    was = stored(k, sid)
    with Page(ui, a, f"opportunity?sid={sid}"):
        press(ui, "lost")
        press(ui, "Close as lost")
        until(ui, "Say why it was lost.")
        assert stored(k, sid) == was, "closed without a reason"
        ui("ui_click", on=re.search(r'^(\w+)  text field "Why it was lost"', ui("ui_elements", find="text field"), re.M)[1])
        ui("ui_type", text="test_reason")
        time.sleep(0.3)
        press(ui, "Close as lost")
        until(ui, was["name"] + " is lost")
    now = stored(k, sid)
    assert now["stage"] == "lost" and now["lost_reason"] == "test_reason" and now.get("closed_at"), now
    assert set(differ(was, now)) <= {"stage", "lost_reason", "closed_at", "probability"}, f"more than the end changed: {differ(was, now)}"


def tap(ui, role, start, seconds=8):
    """What begins with `start`: its id and its place."""
    end = time.time() + seconds
    while True:
        m = re.search(rf'^(\w+)  {role} "{re.escape(start)}[^\n]*?"[^\n]*?  at (\d+),(\d+) size (\d+)x(\d+)', ui("ui_elements", find=start), re.M)
        if m: return m[1], *map(int, m.groups()[1:])
        assert time.time() < end, f"no {role} `{start}`"
        time.sleep(0.1)


def choose_file(ui, button, path):
    ui("ui_click", on=tap(ui, "text field", "Path of a file")[0])
    ui("ui_type", text=path)
    press(ui, button)


def won(ui, a, m):
    sid = m.make("deal")
    ask("deals", "deal_move", req={"deal_sid": sid, "stage": "negotiation", "note": ""})
    was = stored(m.kinds["deal"], sid)
    with Page(ui, a, f"opportunity?sid={sid}"):
        press(ui, "won")
        press(ui, "Close as won")
        until(ui, was["name"] + " is won")
    now = stored(m.kinds["deal"], sid)
    assert now["stage"] == "won" and now.get("closed_at") and now["lost_reason"] == "", now
    assert set(differ(was, now)) <= {"stage", "closed_at", "probability", "lost_reason"}, f"more than the end changed: {differ(was, now)}"


def write(ui, field, text, seconds=8):
    """In the field under the word `field`."""
    _, x, y, _, _ = tap(ui, "text", field, seconds)
    boxes = [(int(b[2]) - y, b[0]) for b in re.findall(r'^(\w+)  (?:text|number) field [^\n]*?  at (\d+),(\d+)', ui("ui_elements", find="field"), re.M) if abs(int(b[1]) - x) < 12 and int(b[2]) > y]
    ui("ui_click", on=min(boxes)[1])
    ui("ui_key", keys=["cmd+a"])
    ui("ui_type", text=text)


def new(ui, a, m):
    """Made from the button on a page: any currency, with cents."""
    ours = lambda: [p for p in ask("finance", "product_list_full") if p["name"] == "test_happ_new"]
    try:
        with Page(ui, a, "products"):
            press(ui, "New product")
            until(ui, "Make it")
            write(ui, "Name", "test_happ_new")
            write(ui, "Price", "1250.75")
            ui("ui_click", on=tap(ui, "text field", "Currency")[0])
            ui("ui_key", keys=["cmd+a"])
            ui("ui_type", text="sek")
            press(ui, "Make it")
            until(ui, "Product made")
        assert [p["price"] for p in ours()] == [["sek", 1250750000]], ours()
    finally:
        for p in ours(): ask("finance", "product_delete", sid=p["sid"])


def guard(ui, a, m):
    """What is not saved is asked about on the way out, and what did not change is not."""
    sid = m.sid("product")
    was = stored(m.kinds["product"], sid)
    asked = lambda: '"Product is not saved"' in ui("ui_elements", find="is not saved")
    with Page(ui, a, f"product?sid={sid}"):
        press(ui, "Edit")
        until(ui, "Cancel")
        ui("ui_key", keys=["Escape"])
        time.sleep(0.5)
        assert not asked() and "button \"Save\"" not in ui("ui_elements", find="Save"), "asks for a form that did not change"
        press(ui, "Edit")
        until(ui, "Cancel")
        write(ui, "Name", "test_changed")
        ui("ui_key", keys=["Escape"])
        until(ui, "Product is not saved")
        press(ui, "Cancel")
        time.sleep(0.5)
        assert "test_changed" in ui("ui_elements", find="test_changed"), "what was typed is gone"
        ui("ui_key", keys=["cmd+s"])
        until(ui, "Product saved")
    assert differ(was, stored(m.kinds["product"], sid)) == {"name": (was["name"], "test_changed")}


def pay(ui, a, m):
    """A change of pay keeps what it does not name, and the history has it beside the first pay. Both stay when the employee goes, so it is only done when it is named."""
    sid = m.make("employee")
    was = stored(m.kinds["employee"], sid)
    with Page(ui, a, f"employee?sid={sid}"):
        press(ui, "Record pay change")
        write(ui, "Salary *", "4321.50")
        press(ui, "Record a pay change")
        until(ui, "Compensation record: done")
    changes = [c for c in ask("hr", "compensation_change_list_full") if c["employee_sid"] == sid]
    now = stored(m.kinds["employee"], sid)
    assert differ(was, now) == {"salary": (was["salary"], [was["salary"][0], 4321500000])} and len(changes) == 2, (differ(was, now), changes)


def unlink(ui, a, m):
    sid, k = m.make("activity"), m.kinds["activity"]
    was = stored(k, sid)
    company = ask("crm", "company_get", sid=was["company_sid"])["name"]
    with Page(ui, a, f"record?kind=activity&sid={sid}&tab=links"):
        until(ui, company)
        # The button beside the company.
        y = tap(ui, "(?:button|link|row)", company)[2]
        end = time.time() + 8
        while True:
            beside = [b for b in re.findall(r'^(\w+)  button "Unlink"  at \d+,(\d+)', ui("ui_elements", find="Unlink"), re.M) if abs(int(b[1]) - y) < 20]
            if beside: break
            assert time.time() < end, "no button Unlink beside the company"
        ui("ui_click", on=beside[0][0])
        until(ui, "Take this link away?")
        ui("ui_click", on=re.findall(r'^(\w+)  button "Unlink"  at', ui("ui_elements", find="Unlink"), re.M)[-1])
        until(ui, "Unlinked")
    assert differ(was, stored(k, sid)) == {"company_sid": (was["company_sid"], "")}, differ(was, stored(k, sid))


def upload(ui, a, m):
    """A page with its own list of files, and the files of any record."""
    path = f"{ROOT}/services/hero_business/happs2/business/happ.otoml"
    size = os.path.getsize(path)
    for w, page in (("contract", "contract?sid="), ("company", "record?kind=company&tab=files&sid=")):
        sid = m.sid(w)
        mine = lambda: [f for f in ask("business", "attachment_list_full") if sid in f[w + "_sids"] and f["name"] == "happ.otoml"]
        with Page(ui, a, page + sid):
            ui("ui_resize", width=1300, height=2400)
            choose_file(ui, "Upload a file", path)
            end = time.time() + 8
            while not mine(): assert time.time() < end, f"no file on the {w}"; time.sleep(0.2)
        for f in mine(): m.made.append(("attachment", f["sid"]))
        assert [f["size"] for f in mine()] == [size], mine()


def days(ui, a, m):
    """An event that repeats: one time left out, another moved by hand. One that does not: longer by hand. Then out as iCal, and in again."""
    import datetime as D
    # By the clock of this machine, as the happ shows it.
    monday = D.datetime.combine(D.date.today() - D.timedelta(days=D.date.today().weekday()), D.time(9))
    at = lambda day, hour=0: int((monday + D.timedelta(days=day, hours=hour)).timestamp())
    clock = lambda t: time.strftime("%H:%M", time.localtime(t))
    cal = ask("calendar", "calendar_set", data={"name": "test_happ_calendar", "is_public": False})
    m.made.append(("calendar", cal))
    event = lambda title, day, **more: ask("calendar", "event_set", data={"title": title, "calendar_sid": cal, "start_time": at(day), "end_time": at(day, 1), "status": "published", "priority": "normal", "transparency": "busy", **more})
    daily = event("test_daily", 0, rrule="FREQ=DAILY;COUNT=4")
    once = event("test_once", 5)
    mine = lambda: [e for e in ask("calendar", "event_list_full") if e["calendar_sid"] == cal]
    times = lambda: sorted((o["event"]["title"], o["start_time"], o["end_time"]) for o in ask("calendar", "event_get_in_range", req={"start_time": at(-1), "end_time": at(8)}) if o["event"]["calendar_sid"] == cal)
    want = [("test_daily", at(d), at(d, 1)) for d in range(4)] + [("test_once", at(5), at(5, 1))]
    assert times() == want, times()
    saved = os.path.expanduser("~/Downloads/test_happ_calendar.ics")
    assert not os.path.exists(saved), saved + " is there already"

    def becomes(what):
        end = time.time() + 8
        while times() != what: assert time.time() < end, f"{times()} and not {what}"; time.sleep(0.2)

    day = lambda d: (monday + D.timedelta(days=d)).strftime("%a %-d %b")
    try:
        with Page(ui, a, f"calendar?cal_filter={cal}"):
            ui("ui_resize", width=1500, height=1000)
            # An hour of the grid and a day of it, in points, from where two of the events lie.
            one, two = tap(ui, r"[\w ]+", f"test_daily, {day(0)}"), tap(ui, r"[\w ]+", f"test_daily, {day(1)}")
            wide, hour = two[1] - one[1], one[4] + 2
            # The third time goes.
            ui("ui_click", on=tap(ui, r"[\w ]+", f"test_daily, {day(2)}")[0])
            press(ui, "Leave out this time")
            press(ui, "Leave it out")
            del want[2]
            becomes(want)
            # The second time goes to Sunday, two hours later: only that time.
            x, y, w, h = tap(ui, r"[\w ]+", f"test_daily, {day(1)}")[1:]
            x0, x5 = x, tap(ui, r"[\w ]+", f"test_once, {day(5)}")[1]
            ui("ui_drag", x=x + w // 2, y=y + h // 3, to_x=x + w // 2 + (x5 - x0) * 5 // 4, to_y=y + h // 3 + 2 * hour)
            want[1] = ("test_daily", at(6, 2), at(6, 3))
            becomes(sorted(want))
            # Twice in a row, while the screen still shows the first place: one changed time, and not two.
            x, y, w, h = tap(ui, r"[\w ]+", f"test_daily, {day(3)}")[1:]
            ui("ui_drag", x=x + w // 2, y=y + h // 3, to_x=x + w // 2, to_y=y + h // 3 + hour)
            ui("ui_drag", x=x + w // 2, y=y + h // 3, to_x=x + w // 2, to_y=y + h // 3 + 2 * hour)
            time.sleep(2)
            twice = [e for e in mine() if e.get("recurrence_id") == at(3)]
            assert len(twice) == 1, twice
            ask("calendar", "event_delete", sid=twice[0]["sid"])
            press(ui, "Today")
            ui("ui_key", keys=["cmd+r"])
            # Its changed time goes as well, and the series stays.
            ui("ui_click", on=tap(ui, r"[\w ]+", f"test_daily, {day(6)}")[0])
            press(ui, "Leave out this time")
            press(ui, "Leave it out")
            del want[1]
            becomes(want)
            # What the card beside it says is the hour that stands in the grid, and the form has the same one. The end goes along with the start.
            ui("ui_click", on=tap(ui, r"[\w ]+", f"test_once, {day(5)}")[0])
            until(ui, f"{(monday + D.timedelta(days=5)).strftime('%-d %b %Y')} {clock(at(5))} to {clock(at(5, 1))}")
            press(ui, "Edit")
            until(ui, "Save")
            if a.pictures: open(f"{a.pictures}/event.png", "wb").write(ui.picture("ui_screenshot"))
            ui("ui_key", keys=["Escape"])
            time.sleep(0.5)
            # The single one is pulled an hour longer.
            x, y, w, h = tap(ui, r"[\w ]+", f"test_once, {day(5)}")[1:]
            ui("ui_drag", x=x + w // 2, y=y + h - 2, to_x=x + w // 2, to_y=y + h - 2 + hour)
            want[-1] = ("test_once", at(5), at(5, 2))
            becomes(want)
            press(ui, "Calendars")
            press(ui, "Save test_happ_calendar as iCal")
            until(ui, "Saved as " + saved)
            for e in sorted(mine(), key=lambda e: e.get("recurrence_parent_sid") == ""): ask("calendar", "event_delete", sid=e["sid"])
            assert times() == []
            press(ui, "Calendars")
            press(ui, "Read an iCal file…")
            choose_file(ui, "Choose the file", saved)
            becomes(want)
    finally:
        if os.path.exists(saved): os.remove(saved)
        for e in mine(): ask("calendar", "event_delete", sid=e["sid"])


def customer(ui, a, m):
    """What is made in a window opens its page, and nothing asks whether it may be lost."""
    ours = lambda: [c["sid"] for c in ask("crm", "company_list_full") if c["name"] == "test_customer"]
    try:
        with Page(ui, a, "customers"):
            press(ui, "Add customer")
            time.sleep(0.5)
            write(ui, "Name", "test_customer")
            ui("ui_click", on=re.findall(r'^(\w+)  button "Add customer"', ui("ui_elements", find="Add customer"), re.M)[-1])
            until(ui, "All about it")
        assert len(ours()) == 1, ours()
    finally:
        for c in ours(): ask("crm", "company_delete", sid=c)


def money(ui, a, m):
    """An amount is what was typed, and one that can not be read is not saved. A save changes only what was changed here."""
    k, sid = m.kinds["product"], m.sid("product")
    was = stored(k, sid)
    with Page(ui, a, f"record?kind=product&sid={sid}"):
        until(ui, "Cancel")
        for text, says in (("12,50", "Price"), ("1.2.3", "Price"), ("", "Price")):
            write(ui, "Price *", text)
            until(ui, "Not filled in right, so it can not be saved yet: " + says)
            ui("ui_key", keys=["cmd+s"])
            time.sleep(0.3)
            assert stored(k, sid) == was, f"`{text}` was saved"
        write(ui, "Price *", "1,250.50")
        write(ui, "Name", "test_money")
        # Somebody else changes another field in the meantime.
        ask("finance", "product_set", data={**ask("finance", "product_get", sid=sid), "category": "test_elsewhere"})
        ui("ui_key", keys=["cmd+s"])
        until(ui, "Product saved")
    now = stored(k, sid)
    assert differ(was, now) == {"price": (was["price"], [was["price"][0], 1250500000]), "name": (was["name"], "test_money"), "category": (was["category"], "test_elsewhere")}, differ(was, now)


def lines(ui, a, m):
    """A line of a quote: the price as it was typed, and none goes without a question."""
    k, sid = m.kinds["quote"], m.make("quote")
    was = stored(k, sid)
    with Page(ui, a, f"quote?sid={sid}"):
        ui("ui_resize", width=1300, height=1400)
        press(ui, "Add line")
        write(ui, "Description", "test_line")
        write(ui, "Unit price", "12x")
        press_off(ui, "Add to quote")
        write(ui, "Unit price", "1,250")
        write(ui, "Tax %", "0")
        press(ui, "Add to quote")
        end = time.time() + 8
        while len(stored(k, sid)["lines"]) == len(was["lines"]): assert time.time() < end, "no line"; time.sleep(0.1)
        now = stored(k, sid)
        assert now["lines"][:-1] == was["lines"] and now["lines"][-1]["unit_price"][1] == 1250000000 and now["lines"][-1]["amount"][1] == 1250000000, now["lines"]
        press(ui, "Take out test_line")
        time.sleep(0.5)
        assert stored(k, sid) == now, "a line went without a question"
        ui("ui_key", keys=["Escape"])
        time.sleep(0.5)
        assert stored(k, sid) == now, "a line went after Escape"


def statement(ui, a, m):
    """The lines of a bank statement: two quick choices both stay, of two equal lines the pressed one changes, and a file shows what it holds before it is added."""
    k, sid = m.kinds["bank_statement"], m.make("bank_statement")
    row = ask("accounting", "bank_statement_get", sid=sid)
    first = next(s for w, s in m.made if w == "account")
    other = ask("accounting", "account_save", data={**{n: v for n, v in ask("accounting", "account_get", sid=first).items() if n not in ("sid", "created_at", "updated_at")}, "code": "test_2", "name": "test_other", "role": "other"})
    m.made.insert(len(m.made) - 1, ("account", other if isinstance(other, str) else other["sid"]))
    line = lambda who, units, **more: {"date": 1781532000, "amount": {"amount": ["eur", units * 1000000], "negative": True}, "counterparty": who, "communication": "test", **more}
    same = [line("test_same", 5), line("test_same", 5), line("test_else", 7)]
    ask("accounting", "bank_statement_set", data={**row, "status": "open", "lines": same})
    now = lambda: stored(k, sid)["lines"]

    def becomes(what, why):
        end = time.time() + 8
        while not what(now()): assert time.time() < end, f"{why}: {now()}"; time.sleep(0.2)

    def account(name):
        """Of the last line that has none."""
        boxes = re.findall(r'^(\w+)  button "Not decided"[^\n]*?  at \d+,(\d+)', ui("ui_elements", find="Not decided"), re.M)
        ui("ui_click", on=max(boxes, key=lambda b: int(b[1]))[0])
        ui("ui_click", on=tap(ui, "text", name)[0])
        time.sleep(0.2)

    with Page(ui, a, f"bank_statement?sid={sid}"):
        ui("ui_resize", width=1500, height=1200)
        until(ui, "test_else")
        account("test_2")
        account("test_2")
        becomes(lambda l: [bool(x.get("account_sid")) for x in l] == [False, True, True], "not the two that were chosen")
        for b in re.findall(r'^(\w+)  button "Remove"  at \d+,(\d+)', ui("ui_elements", find="Remove"), re.M)[:1]: ui("ui_click", on=b[0])
        until(ui, "The line is removed from the statement.")
        ui("ui_click", on=re.findall(r'^(\w+)  button "Remove"  at', ui("ui_elements", find="Remove"), re.M)[-1])
        becomes(lambda l: [(x["counterparty"], bool(x.get("account_sid"))) for x in l] == [("test_same", True), ("test_else", True)], "the wrong line went")
        # The file: one line of it is there already, and one can not be read.
        ask("accounting", "bank_statement_set", data={**ask("accounting", "bank_statement_get", sid=sid), "lines": now() + [{**line("Test fee", 5, bank_reference="test_ref_3"), "date": 1796342400}]})
        press(ui, "Import CSV")
        choose_file(ui, "Choose a CSV file", f"{ROOT}/integration_test/movements.csv")
        until(ui, "Add 2 lines")
        # The window becomes as high as the lines need.
        time.sleep(0.8)
        assert len(now()) == 3, "added before it was asked for"
        if a.pictures: open(f"{a.pictures}/import.png", "wb").write(ui.picture("ui_screenshot"))
        press(ui, "Add 2 lines")
        becomes(lambda l: len(l) == 5, "the lines of the file")
        got = [(x["counterparty"], x["communication"], x["amount"]["amount"][1], x["amount"]["negative"], x["bank_reference"]) for x in now()[3:]]
        assert got == [("Test, Sons & Co", "Rent; december", 1250500000, True, "test_ref_1"), ('Test "Quoted"', "Coffee", 12500000, False, "test_ref_2")], got


def columns(ui, a, m):
    """Files of other banks: out and in told by a word, or in two columns; and one in which the amount may be the balance, so that it is asked. The same line in each, and a reference that is known does not stand in the way of another movement."""
    k, sid = m.kinds["bank_statement"], m.make("bank_statement")
    day = lambda d: 1796083200 + (d - 1) * 86400  # December 2026
    line = lambda d, micro, text, **more: {"date": day(d), "amount": {"amount": ["eur", abs(micro)], "negative": micro < 0}, "communication": text, **more}
    row = ask("accounting", "bank_statement_get", sid=sid)
    reset = lambda lines=[]: ask("accounting", "bank_statement_set", data={**row, "status": "open", "lines": lines})
    # The statement of the test before this one is of the same account.
    for w, other in m.made:
        if w == "bank_statement" and other != sid: ask("accounting", "bank_statement_set", data={**ask("accounting", "bank_statement_get", sid=other), "lines": []})
    want = [(day(2), -1250500000, "test_rent"), (day(3), 300000000, "test_sale")]
    now = lambda: [(x["date"], x["amount"]["amount"][1] * (-1 if x["amount"]["negative"] else 1), x["communication"]) for x in stored(k, sid)["lines"]]
    for file in ("sign", "apart", "bare"):
        reset()
        with Page(ui, a, f"bank_statement?sid={sid}"):
            ui("ui_resize", width=1500, height=1300)
            press(ui, "Import CSV")
            choose_file(ui, "Choose a CSV file", f"{ROOT}/integration_test/movements_{file}.csv")
            if file == "bare":
                until(ui, "Which column holds the amount? It can not be told from the file, and a balance looks the same.")
                press_off(ui, "Add 0 lines")
                time.sleep(0.8)
                if a.pictures: open(f"{a.pictures}/columns.png", "wb").write(ui.picture("ui_screenshot"))
                ui("ui_click", on=tap(ui, "button", "Choose the column")[0])
                ui("ui_click", on=tap(ui, "text", "Column 3: -1250.50")[0])
            until(ui, "Add 2 lines")
            time.sleep(0.8)
            press(ui, "Add 2 lines")
            end = time.time() + 8
            while now() != want: assert time.time() < end, f"{file}: {now()}"; time.sleep(0.2)
    # Of the file of `statement`: one line with a known reference and another day, and one that is there.
    reset([line(3, 7000000, "test", bank_reference="test_ref_1"), line(4, -5000000, "test", bank_reference="test_ref_3")])
    with Page(ui, a, f"bank_statement?sid={sid}"):
        ui("ui_resize", width=1500, height=1300)
        press(ui, "Import CSV")
        choose_file(ui, "Choose a CSV file", f"{ROOT}/integration_test/movements.csv")
        until(ui, "This reference is there, with another day or amount")
        until(ui, "Seems to be there already")
        until(ui, "Add 2 lines")


def late(ui, a, m):
    """What is typed while an answer is on its way stays: the keys come in one go, so the last ones are there before the company is made."""
    ours = lambda: [c for c in ask("crm", "company_list_full") if c["name"].startswith("test_late")]
    try:
        with Page(ui, a, "customers"):
            press(ui, "Add customer")
            time.sleep(0.8)
            write(ui, "Name", "test_late")
            time.sleep(0.3)
            ui("ui_key", keys=["Enter", "x", "y"])
            end = time.time() + 8
            while not ours(): assert time.time() < end, "no company"; time.sleep(0.1)
            time.sleep(1)
            assert '"test_latexy"' in ui("ui_elements", find="test_late"), "what was typed is gone"
        assert [c["name"] for c in ours()] == ["test_late"], ours()
    finally:
        for c in ours(): ask("crm", "company_delete", sid=c["sid"])


def leave(ui, a, m):
    """A request for leave is read again before it is decided: what was written elsewhere stays, and one that became another is not decided."""
    k, sid = m.kinds["time_off"], m.make("time_off")
    change = lambda **x: ask("hr", "time_off_set", data={**ask("hr", "time_off_get", sid=sid), **x})
    change(status="requested", notes="test_leave")

    def decide(what):
        y = tap(ui, "text", "test_leave")[2]
        menus = re.findall(r'^(\w+)  button "Actions for[^\n]*?  at \d+,(\d+)', ui("ui_elements", find="Actions for"), re.M)
        ui("ui_click", on=min(menus, key=lambda b: abs(int(b[1]) - y))[0])
        ui("ui_click", on=tap(ui, r"[\w ]+", what)[0])

    with Page(ui, a, "time_off"):
        ui("ui_resize", width=1500, height=1200)
        until(ui, "test_leave")
        was = stored(k, sid)
        change(notes="test_leave elsewhere")
        decide("Approve")
        until(ui, "Request approved")
        assert differ(was, stored(k, sid)) == {"status": ("requested", "approved"), "notes": ("test_leave", "test_leave elsewhere")}
        time.sleep(1)
        change(days=9.0)
        decide("Reject")
        until(ui, "The request was changed in the meantime: look at it again")
        assert stored(k, sid)["status"] == "approved"


def yen(ui, a, m):
    """A currency without cents takes none, shows none, and the tax over it is a whole amount."""
    k, sid = m.kinds["product"], m.make("product")
    with Page(ui, a, f"record?kind=product&sid={sid}"):
        until(ui, "Cancel")
        ui("ui_click", on=tap(ui, "text field", "Currency of price")[0])
        ui("ui_key", keys=["cmd+a"])
        ui("ui_type", text="jpy")
        write(ui, "Price *", "105.50")
        until(ui, "JPY has no cents: a whole amount, please")
        write(ui, "Price *", "105")
        press(ui, "Save")
        until(ui, "Product saved")
    assert stored(k, sid)["price"] == ["jpy", 105000000], stored(k, sid)["price"]
    k, sid = m.kinds["quote"], m.make("quote")
    zero = ["jpy", 0]
    ask("crm", "quote_set", data={**ask("crm", "quote_get", sid=sid), "lines": [], "subtotal": zero, "tax": zero, "total": zero})
    with Page(ui, a, f"quote?sid={sid}"):
        ui("ui_resize", width=1300, height=1400)
        press(ui, "Add line")
        write(ui, "Description", "test_yen")
        write(ui, "Unit price", "105")
        write(ui, "Tax %", "10")
        press(ui, "Add to quote")
        until(ui, "Line added")
        until(ui, "Total JPY 116")
    assert [stored(k, sid)[n][1] for n in ("subtotal", "tax", "total")] == [105000000, 11000000, 116000000], stored(k, sid)


def both(ui, a, m):
    """The same field changed here and elsewhere: it is said, nothing is written over, and the rest that was typed stays. A save that fails is seen. A line of the bank that is booked can not be taken out."""
    k, sid = m.kinds["product"], m.make("product")
    was = stored(k, sid)
    with Page(ui, a, f"record?kind=product&sid={sid}"):
        until(ui, "Cancel")
        write(ui, "Name", "test_here")
        write(ui, "Category", "test_mine")
        ask("finance", "product_set", data={**ask("finance", "product_get", sid=sid), "name": "test_there"})
        ui("ui_key", keys=["cmd+s"])
        until(ui, "Not saved: Name was changed elsewhere while this form was open.")
        assert differ(was, stored(k, sid)) == {"name": (was["name"], "test_there")}
        press(ui, "Show what is there now")
        time.sleep(0.5)
        ui("ui_key", keys=["cmd+s"])
        until(ui, "Product saved")
        assert differ(was, stored(k, sid)) == {"name": (was["name"], "test_there"), "category": (was["category"], "test_mine")}, stored(k, sid)
    k, sid = m.kinds["event"], m.make("event")
    was = stored(k, sid)
    with Page(ui, a, f"record?kind=event&sid={sid}"):
        ui("ui_resize", width=1300, height=1600)
        until(ui, "Cancel")
        write(ui, "Rrule", "test_rule")
        ui("ui_key", keys=["cmd+s"])
        end = time.time() + 8
        while "rrule `test_rule`" not in ui("ui_elements", find="test_rule"): assert time.time() < end, "the refusal does not show"; time.sleep(0.1)
    assert stored(k, sid) == was
    k, sid = m.kinds["bank_statement"], m.make("bank_statement")
    entry = m.sid("journal_entry")
    line = {"date": 1781532000, "amount": {"amount": ["eur", 5000000], "negative": True}, "communication": "test_booked"}
    ask("accounting", "bank_statement_set", data={**ask("accounting", "bank_statement_get", sid=sid), "lines": [{**line, "entry_sid": entry}, {**line, "communication": "test_open"}]})
    with Page(ui, a, f"record?kind=bank_statement&sid={sid}"):
        ui("ui_resize", width=1300, height=1800)
        until(ui, "booked")
        time.sleep(0.5)
        assert len(re.findall(r'^\w+  button "Remove"', ui("ui_elements", find="Remove"), re.M)) == 1, "a booked line can be taken out"
        if a.pictures: open(f"{a.pictures}/booked.png", "wb").write(ui.picture("ui_screenshot"))
    ask("accounting", "bank_statement_set", data={**ask("accounting", "bank_statement_get", sid=sid), "lines": []})


def begun(ui, a, m):
    """A new event ends an hour after it starts, also when the start moves; a new invoice is due in thirty days; and where only one record can be chosen it is that one."""
    import datetime as D
    hours = lambda: re.findall(r'text field "--:--" = "(\d\d:\d\d)"', ui("ui_elements", find="--:--"))
    with Page(ui, a, "record?kind=event"):
        ui("ui_resize", width=1300, height=1600)
        until(ui, "Make it")
        time.sleep(0.5)
        start, end = hours()
        assert (int(end[:2]) - int(start[:2])) % 24 == 1 and start[3:] == end[3:] == "00", (start, end)
        if a.pictures: open(f"{a.pictures}/new_event.png", "wb").write(ui.picture("ui_screenshot"))
        ui("ui_click", on=re.search(r'^(\w+)  text field "--:--"', ui("ui_elements", find="--:--"), re.M)[1])
        ui("ui_key", keys=["cmd+a"])
        ui("ui_type", text="10:15")
        ui("ui_key", keys=["Enter"])
        time.sleep(0.5)
        assert hours() == ["10:15", "11:15"], hours()
    with Page(ui, a, "invoices"):
        ui("ui_resize", width=1300, height=1000)
        press(ui, "New invoice")
        until(ui, "Due")
        time.sleep(0.8)
        said = re.findall(r'button "(\d+)" = "(Month|Day|Year)"', ui("ui_elements", find="Month") + "\n" + ui("ui_elements", find="Day") + "\n" + ui("ui_elements", find="Year"))
        for day in (D.date.today(), D.date.today() + D.timedelta(days=30)):
            for n, what in ((day.year, "Year"), (day.month, "Month"), (day.day, "Day")): assert (str(n), what) in said, (day, said)
    # A kind of record that needs another one, of which there is one.
    few = {}
    for w, k in m.kinds.items():
        if k["full"]: few[w] = len(ask(k["d"], w + "_list"))
    for w, k in m.kinds.items():
        t = m.spec(k["d"])[k["t"]]
        for n in t.get("required", []):
            to = m.by_type.get(t["properties"][n].get("x-ref", ""), "")
            if not k["full"] or not k["make"] or few.get(to) != 1: continue
            with Page(ui, a, f"record?kind={w}"):
                ui("ui_resize", width=1300, height=1600)
                until(ui, "Make it")
                time.sleep(0.5)
                field = m.kinds[to]["one"].lower()
                assert f'text field "Find {field}…" = "' in ui("ui_elements", find=f"Find {field}"), f"the only {field} is not chosen for a new {w}"
            return
    print("     no kind here has just one record, so that is not tried")


def inside(ui, a, m):
    """A record that is not there yet is made over the form and chosen in it, and what was typed in the form stays. Escape asks."""
    k, sid = m.kinds["activity"], m.make("activity")
    ask("crm", "activity_set", data={**ask("crm", "activity_get", sid=sid), "company_sid": ""})
    was = stored(k, sid)
    ours = lambda: [c["sid"] for c in ask("crm", "company_list_full") if c["name"] == "test_inside"]
    try:
        with Page(ui, a, f"record?kind=activity&sid={sid}"):
            ui("ui_resize", width=1300, height=1100)
            until(ui, "Cancel")
            write(ui, "Subject *", "test_typed")
            press(ui, "New company")
            until(ui, "Make it")
            time.sleep(0.5)
            write(ui, "Name *", "test_inside")
            ui("ui_key", keys=["Escape"])
            until(ui, "Company is not saved")
            press(ui, "Cancel")
            time.sleep(0.5)
            press(ui, "customer")
            press(ui, "Make it")
            until(ui, "Company made")
            time.sleep(0.5)
            press(ui, "Save")
            until(ui, "Activity saved")
        assert differ(was, stored(k, sid)) == {"subject": (was["subject"], "test_typed"), "company_sid": ("", ours()[0])}, differ(was, stored(k, sid))
    finally:
        for c in ours(): ask("crm", "company_delete", sid=c)


def link(ui, a, m):
    """Cmd+K finds any record. Cmd+L links one with any other, or makes a new one between the two."""
    k, deal, product = m.kinds["activity"], m.sid("deal"), m.sid("product")
    sid = m.make("activity")
    ask("crm", "activity_set", data={**ask("crm", "activity_get", sid=sid), "company_sid": "", "subject": "test_link"})
    was = stored(k, sid)
    to = ask("crm", "company_set", data={"name": "test_link_company", "types": ["customer"]})
    m.made.append(("company", to if isinstance(to, str) else to["sid"]))

    def find(key, text, kind):
        ui("ui_key", keys=[key])
        time.sleep(0.5)
        ui("ui_type", text=f"{text} {kind}")
        tap(ui, "text", kind)
        time.sleep(0.5)
        ui("ui_key", keys=["Enter"])

    with Page(ui, a, "main"):
        until(ui, "Today")
        find("cmd+k", was["subject"], "Activity")
        until(ui, "All activities")
        until(ui, "Save")
        find("cmd+l", "test_link_company", "Company")
        press(ui, f"Company of {was['subject']}")
        until(ui, "Linked")
    assert differ(was, stored(k, sid)) == {"company_sid": ("", m.made[-1][1])}, differ(was, stored(k, sid))
    with Page(ui, a, f"record?kind=deal&sid={deal}"):
        ui("ui_resize", width=1300, height=1100)
        until(ui, "Save")
        find("cmd+l", ask("finance", "product_get", sid=product)["name"], "Product")
        ui("ui_click", on=tap(ui, "button", "New note between the two")[0])
        until(ui, "New note")
        write(ui, "Title", "test_between")
        write(ui, "Body *", "test")
        press(ui, "Make it")
        until(ui, "Note made")
    notes = [n for n in ask("notes", "note_list_full") if n["title"] == "test_between"]
    for n in notes: m.made.append(("note", n["sid"]))
    assert [(n["deal_sids"], n["product_sids"]) for n in notes] == [([deal], [product])], notes


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--hnav", default=os.path.expanduser("~/hero/bin/hnav"))
    p.add_argument("--pictures", default="")
    p.add_argument("kinds", nargs="*")
    a = p.parse_args()
    m, bad = Maker(), 0
    with Ui() as ui:
        try:
            for w, k in m.kinds.items():
                # A payslip belongs to a pay run, which pays the real employees of this Hero.
                if a.kinds and w not in a.kinds or not k["full"] or not k["save"] or w == "payslip" or w in LEAVES and w not in a.kinds: continue
                try:
                    sid = m.make(w) if w in LEAVES else m.sid(w)
                    keeps(ui, a, k, sid)
                    if w in PAGES: keeps(ui, a, k, sid, PAGES[w] + sid, edit=True)
                    if w == "deal": lost(ui, a, k, sid)
                    print("ok  ", w)
                except Exception as e: bad += 1; print("BAD ", w, str(e)[:600])
            for f in (new, customer, money, lines, statement, columns, late, leave, yen, both, begun, inside, link, guard, pay, won, unlink, upload, days):
                if a.kinds and f.__name__ not in a.kinds or f.__name__ in LEAVES and f.__name__ not in a.kinds: continue
                try: f(ui, a, m); print("ok  ", f.__name__)
                except Exception as e: bad += 1; print("BAD ", f.__name__, type(e).__name__, str(e)[:600])
        finally: m.clean()
    sys.exit(bad > 0)
