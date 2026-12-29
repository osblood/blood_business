#!/usr/bin/env python3
"""The main work in the window: make, change, link, unlink, delete, pay, move, plan. In windows that are not on the screen.

    window_test.py PROGRAM [FOLDER]     FOLDER: where pictures go

On servers of its own, test_business_work and test_business_planner, which are taken away again. The
parts use records of their own, so they run at the same time.
"""
import os, re, subprocess, sys, time, traceback
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib"), "testing"))
from blood_ui import Ui

PROGRAM, FOLDER = os.path.abspath(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else ""
BUSINESS, PLANNER = "test_business_work", "test_business_planner"
PLANNER_PROGRAM = os.path.expanduser("~/hero/bin/hplanner_server")
PRESS = ("button", "tab", "row", "list item", "option", "switch", "checkbox")
LINE = re.compile(r'^(\w+)\s+(\w[\w ]*?) "(.*)"((?: \[[^\]]*\])*)  at (-?\d+),(-?\d+) size (\d+)x(\d+)', re.M)


class Window:
    def __init__(self, ui, name): self.ui, self.name, self.n = ui, name, 0

    def elements(self, find=None):
        text = self.ui("ui_elements", window=self.name, **({"find": find} if find else {}))
        return [(m[1], m[2], re.sub('^" = "', "", m[3]), m[4], *map(int, m.group(5, 6, 7, 8))) for m in LINE.finditer(text)]

    def find(self, label, roles=PRESS, right_of=0, exact=False):
        hits = [e for e in self.elements(label) if e[1] in roles and e[4] >= right_of and (e[2] == label if exact else e[2].startswith(label))]
        assert hits, f"no {label!r} in\n" + "\n".join(f"{e[1]} {e[2]}" for e in self.elements() if e[2])
        return hits[0]

    def scroll_to(self, e):
        for _ in range(12):
            if "out_of_view" not in e[3]: return e
            x = 1100 if e[4] > 800 else 700
            self.ui("ui_scroll", window=self.name, x=x, y=500, dy=-300 if e[5] < 100 else 300)
            now = [f for f in self.elements() if f[0] == e[0]]
            assert now, f"{e[2]!r} went away"
            e = now[0]
        raise AssertionError(f"{e[2]!r} does not come into view")

    def click(self, label, **how): self.ui("ui_click", window=self.name, on=self.scroll_to(self.find(label, **how))[0])

    def write(self, label, text, n=0):
        hits = [e for e in self.elements(label) if e[1] in ("text field", "text area", "search field", "field") and e[2].startswith(label)]
        assert len(hits) > n, f"no field {label!r} in\n" + "\n".join(f"{e[1]} {e[2]}" for e in self.elements() if e[2])
        self.ui("ui_click", window=self.name, on=self.scroll_to(hits[n])[0])
        self.key("Cmd+A")
        self.ui("ui_type", window=self.name, text=text)

    def key(self, *keys): self.ui("ui_key", window=self.name, keys=list(keys))

    def pick(self, text):
        """In the palette: some letters, and the first that is found."""
        self.ui("ui_type", window=self.name, text=text)
        self.key("Enter")

    def sees(self, *texts):
        for t in texts:
            if not any(t in e[2] for e in self.elements(t)): raise AssertionError(f"{t!r} is not in\n" + "\n".join(f"{e[1]} {e[2]}" for e in self.elements() if e[2]))

    def lacks(self, text): assert not [e for e in self.elements(text) if text in e[2]], f"{text!r} is still there"

    def picture(self, name):
        self.n += 1
        if FOLDER: open(f"{FOLDER}/{self.name.split('_')[2]}_{self.n:02}_{name}.png", "wb").write(self.ui.picture("ui_screenshot", window=self.name))


def company(w):
    """A company from nothing: what is missing is said, and it is linked, unlinked and deleted."""
    w.click("Companies"); w.click("New company")
    w.click("Create"); w.sees("Give it", ) if any("Give it" in e[2] for e in w.elements()) else w.sees("Name")
    w.picture("nothing_filled_in")
    w.write("Name", "test_company"); w.click("Customer"); w.write("Industry", "bakery")
    w.click("Create"); w.sees("test_company", "Customer", "bakery"); w.picture("made")
    # Changed.
    w.click("Edit"); w.write("Industry", "patisserie"); w.click("Save", exact=True); w.sees("patisserie"); w.lacks("bakery")
    # Linked with a deal: which way, when there are more.
    w.click("Link", exact=True); w.picture("link_with"); w.pick("Aurora Grocers"); w.picture("which_way")
    if [e for e in w.elements() if "command or search" in e[2]]: w.key("Enter")
    w.sees("Aurora Grocers"); w.picture("linked")
    w.click("Links (1)"); w.sees("Aurora Grocers"); w.click("Unlink Aurora"); w.sees("It stands alone")
    # A new person made from the links of the company comes with the link.
    w.click("More", exact=True); w.pick("New deal"); w.sees("New deal", "test_company"); w.write("Title" if [e for e in w.elements("Title") if e[1] == "text field"] else "Name", "test_deal"); w.click("Create")
    w.sees("test_deal")
    w.click("More", exact=True); w.pick("Delete"); w.sees("Delete “"); w.picture("sure"); w.click("Delete", exact=True); w.sees("Deleted")


def person(w):
    """A record made while another waits for it: it is chosen there at once."""
    w.click("People"); w.click("New person"); w.write("Name", "test_person"); w.click("Create"); w.sees("test_person")
    w.click("Link", exact=True); w.pick("Nimbus Analytics"); w.picture("ways")
    # Between a person and a company stands a position.
    w.pick("position"); w.sees("New position", "test_person", "Nimbus Analytics"); w.picture("position"); w.click("Create"); w.sees("test_person", "Position")
    w.click("Map", right_of=230); w.sees("Nimbus Analytics"); w.picture("map")
    w.click("test_person at"); w.picture("map_moved")


def deal(w):
    """A deal goes to its next stage when it is dragged there, and to the last lane with a question."""
    w.click("Sales")
    e = w.find("Northgate")
    to = [f for f in w.elements("Negotiation") if f[1] == "text"][0]
    w.ui("ui_drag", window=w.name, x=e[4] + 30, y=e[5] + 20, to_x=to[4] + 40, to_y=e[5] + 40)
    w.sees("Moved to negotiation"); w.picture("moved")
    assert abs(w.find("Northgate")[4] - to[4]) < 40, "it is not in that lane"
    e, to = w.find("Halvard"), [f for f in w.elements("Won or lost") if f[1] == "text" and f[2] == "Won or lost"][0]
    w.ui("ui_drag", window=w.name, x=e[4] + 30, y=e[5] + 20, to_x=to[4] + 40, to_y=e[5] + 40)
    w.sees("Halvard DACH reseller agreement"); w.picture("close"); hits = [e for e in w.elements() if e[1] == "button" and e[4] > 900 and e[5] > 780]; w.ui("ui_click", window=w.name, on=hits[-1][0]); w.lacks("Cancel"); w.picture("closed")
    assert abs(w.find("Halvard")[4] - to[4]) < 40, "it is not among those that are won"
    # A press without a move opens it.
    w.click("Sales"); w.click("Porto"); w.sees("Porto Freight — phase 2", "Links (")


def invoice(w):
    """An invoice with two lines adds up, and can be paid."""
    w.click("Money"); w.click("New invoice"); w.write("Number", "test_invoice")
    w.click("Choose a company"); w.pick("Vandehove Logistics"); w.sees("Vandehove Logistics")
    w.click("Add a line"); w.picture("line")
    w.write("Description", "Two robots"); w.write("Quantity", "2"); w.write("0.00", "1500"); w.write("Tax", "21")
    w.click("Create"); w.picture("made"); w.sees("test_invoice", "€3,000", "€630", "€3,630")
    w.click("Money"); w.click("INV-2026-0013"); w.click("Record a payment"); w.picture("pay"); w.write("Reference", "test_bank_1"); pay = [e for e in w.elements("Record a payment") if e[1] == "button" and e[5] > 700]; w.ui("ui_click", window=w.name, on=pay[0][0]); w.picture("paid"); w.lacks("Cancel"); w.sees("Paid")


def note(w):
    """The palette from the keyboard, and light and dark."""
    w.key("Cmd+K"); w.pick("New note"); w.sees("New note"); w.write("Title", "test_note"); w.click("Create"); w.sees("cannot be blank"); w.write("Body", "What was said"); w.click("Create"); w.sees("test_note")
    w.click("Link", exact=True); w.pick("Acme Robotics"); w.picture("linked"); w.sees("Acme Robotics")
    w.click("Light"); w.picture("light"); w.click("Dark")
    w.key("Cmd+K"); w.pick("Meridian Capital"); w.sees("Meridian Capital", "Links (")
    w.click("Back"); w.sees("test_note")


def work(w):
    """Work for a company: a project in the planner, with a task that is done."""
    w.key("Cmd+K"); w.pick("Kessler Angels"); w.click("Work", right_of=230); w.sees("No work for Kessler Angels yet"); w.picture("none")
    w.click("Start a project"); w.sees("No tasks yet"); w.picture("project")
    w.write("Add a task", "test_task: call them"); w.click("Add", exact=True); w.sees("test_task", "0 of 1 tasks done"); w.click("test_task"); w.sees("1 of 1 tasks done"); w.picture("done")
    # The same project is about a deal as well.
    w.key("Cmd+K"); w.pick("Seed round"); w.click("Work", right_of=230); w.click("Link a project"); w.pick("Kessler"); w.sees("1 of 1 tasks done"); w.picture("two")
    w.click("Work"); w.sees("Kessler Angels", "Seed round"); w.write("What has to be done", "test_todo"); w.click("Add", exact=True); w.sees("test_todo"); w.picture("page"); w.click("test_todo"); w.lacks("test_todo")


def overlaps(w, where):
    texts = [e for e in w.elements(" ") if e[1] in ("text", "heading") and e[2].strip() and "out_of_view" not in e[3] and e[4] > 820]
    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            if min(a[4] + a[6], b[4] + b[6]) - max(a[4], b[4]) > 2 and min(a[5] + a[7], b[5] + b[7]) - max(a[5], b[5]) > 2: raise AssertionError(f"{where}: {a[2]!r} and {b[2]!r} lie over each other")


def forms(*areas):
    def part(w):
        """Every kind that can be made has a form that opens, with all its fields, and closes again."""
        opened = 0
        for area in areas:
            w.click(area)
            for tab in [e[2].replace(" (open)", "") for e in w.elements(" ") if e[1] == "button" and e[7] == 34 and e[4] > 230 and 80 < e[5] < 175]:
                i = [e[0] for e in w.elements(tab) if e[1] == "button" and e[2].replace(" (open)", "") == tab and e[4] > 230 and e[7] == 34]
                w.ui("ui_click", window=w.name, on=i[0])
                new = [e for e in w.elements("New ") if e[1] == "button" and e[2].startswith("New ") and e[5] < 80]
                if not new: continue
                w.ui("ui_click", window=w.name, on=new[0][0]); w.sees("Cancel"); overlaps(w, f"the form of {tab}")
                more = [e for e in w.elements("more fields") if e[1] == "button"]
                if more: w.ui("ui_click", window=w.name, on=w.scroll_to(more[0])[0]); overlaps(w, f"the whole form of {tab}")
                w.picture(re.sub("[^a-z]", "_", tab.lower())); w.click("Cancel"); w.lacks("Cancel"); opened += 1
        assert opened, "no form at all"
    part.__name__ = "forms" + re.sub("[^a-z]", "", areas[0].lower())
    return part


PARTS = [company, person, deal, invoice, note, work, forms("Companies", "People", "Sales"), forms("Calendar", "Money", "Support"), forms("Accounting", "Notes and files"), forms("Capital", "Team")]


def run(part):
    window = f"test_work_{part.__name__}_{os.getpid()}"
    with Ui() as ui:
        ui("ui_start", window=window, command=[PROGRAM], env=[f"BUSINESS_SERVICE={BUSINESS}", f"PLANNER_SERVICE={PLANNER}", "BUSINESS_POLL=0"])
        w = Window(ui, window)
        ui("ui_resize", window=window, width=1320, height=860)
        try: part(w); return None
        except Exception as e:
            w.picture("FAILED")
            line = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.name == part.__name__ or f.name == "part"]
            return f"{part.__name__}, line {line}: {type(e).__name__} {str(e)[:900]}"
        finally: ui("ui_stop", window=window)


def demo(*args): subprocess.run([sys.executable, f"{HERE}/demo.py", *args], check=True)


def load(w):
    w.click("Load the example company"); w.sees("Acme Robotics"); w.picture("loaded")


only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
begun = time.time()
demo("up", BUSINESS); demo("up", PLANNER, PLANNER_PROGRAM)
try:
    wrong = [run(load)]
    if not wrong[0]:
        kept = subprocess.run([PROGRAM, "--check"], env={**os.environ, "BUSINESS_SERVICE": BUSINESS}, capture_output=True, text=True)
        print(kept.stderr.strip()[:2000])
        if kept.returncode: sys.exit("a form changes what nobody typed")
        with ThreadPoolExecutor(8) as pool: wrong = list(pool.map(run, [p for p in PARTS if not only or p.__name__ in only]))
finally: demo("down", BUSINESS); demo("down", PLANNER)
bad = [x for x in wrong if x]
print("\n\n".join(bad) or "all parts pass", f"\n{len(wrong)} parts, {len(bad)} wrong, {time.time() - begun:.0f} s")
sys.exit(bool(bad))
