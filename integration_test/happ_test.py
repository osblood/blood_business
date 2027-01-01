#!/usr/bin/env python3
"""The happ loses nothing: a record of each kind with every field filled is opened in its form, saved without a change,
and must be what it was. The same from the pages with a form of their own, and a deal that is lost needs a reason.
On the real service of this Hero, in windows that are not on the screen.

    happ_test.py [--hnav PROGRAM] [--pictures FOLDER] [KIND]...

What it makes has a name that starts with test_ and is taken away again, also when something fails.
"""
import argparse, json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAPP = f"{ROOT}/services/hero_business/happs2/business"
NAVIGATOR = os.environ.get("BLOOD_NAVIGATOR") or os.path.expanduser("~/hero/code/blood_navigator")
sys.path.insert(0, f"{NAVIGATOR}/examples/test")
from tour_test import Router, Ui

SERVICE = os.environ.get("BUSINESS_SERVICE") or "blood_business"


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
        ui("ui_click", on=re.search(r'^(\w+)  text field ""', ui("ui_elements", find="text field"), re.M)[1])
        ui("ui_type", text="test_reason")
        time.sleep(0.3)
        press(ui, "Close as lost")
        until(ui, was["name"] + " is lost")
    now = stored(k, sid)
    assert now["stage"] == "lost" and now["lost_reason"] == "test_reason" and now.get("closed_at"), now
    assert set(differ(was, now)) <= {"stage", "lost_reason", "closed_at", "probability"}, f"more than the end changed: {differ(was, now)}"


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
                if a.kinds and w not in a.kinds or not k["full"] or not k["save"] or w == "payslip": continue
                try:
                    keeps(ui, a, k, m.sid(w))
                    if w in PAGES: keeps(ui, a, k, m.sid(w), PAGES[w] + m.sid(w), edit=True)
                    if w == "deal": lost(ui, a, k, m.sid(w))
                    print("ok  ", w)
                except Exception as e: bad += 1; print("BAD ", w, str(e)[:600])
        finally: m.clean()
    sys.exit(bad > 0)
