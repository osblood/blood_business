#!/usr/bin/env python3
"""No text may lie over another, or outside the window: every page, tab and side of a record, in three sizes.

    layout_test.py PROGRAM [FOLDER]     FOLDER: a picture of each page that is wrong

The parts have windows of their own and run at the same time. Reads only; needs the example company (demo.py up).
"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib"), "testing"))
from blood_ui import Ui

PROGRAM, FOLDER = os.path.abspath(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else ""
SERVICE = os.environ.get("BUSINESS_SERVICE", "test_business_app")
SIZES = [(1320, 860), (980, 700), (1720, 1000)]
AREAS = ["Companies", "People", "Sales", "Calendar", "Money", "Accounting", "Capital", "Team", "Support", "Notes and files"]
LINE = re.compile(r'^(\w+)\s+(\w[\w ]*?) "(.*)"( \[[^\]]*\])*  at (-?\d+),(-?\d+) size (\d+)x(\d+)', re.M)


class Window:
    def __init__(self, ui, name): self.ui, self.name, self.wrong, self.seen = ui, name, [], 0

    def elements(self, find=None):
        text = self.ui("ui_elements", window=self.name, **({"find": find} if find else {}))
        return [(m[1], m[2], m[3], m[4] or "", *map(int, m.group(5, 6, 7, 8))) for m in LINE.finditer(text)]

    def click(self, label, must=True, exact=False):
        for e in self.elements(label):
            if e[1] in ("button", "tab", "row", "list item") and (e[2] == label if exact else re.sub('^" = "', "", e[2]).startswith(label)):
                self.ui("ui_click", window=self.name, on=e[0]); return True
        assert not must, f"no {label!r}"
        return False

    def tab(self, label):
        # The bar at the left may have a place of the same name.
        i = [e[0] for e in self.elements(label) if e[1] == "button" and e[2].replace(" (open)", "") == label and e[4] > 230 and e[7] == 34]
        self.ui("ui_click", window=self.name, on=i[0])

    def look(self, where):
        self.seen += 1
        texts = [e for e in self.elements(" ") if e[1] in ("text", "heading") and e[2].strip() and "out_of_view" not in e[3]]
        bad = []
        for i, a in enumerate(texts):
            if a[4] + a[6] > self.size[0] + 1: bad.append(f"{a[2]!r} goes out of the window")
            for b in texts[i + 1:]:
                w = min(a[4] + a[6], b[4] + b[6]) - max(a[4], b[4])
                h = min(a[5] + a[7], b[5] + b[7]) - max(a[5], b[5])
                if w > 2 and h > 2: bad.append(f"{a[2]!r} and {b[2]!r} lie over each other")
        if bad:
            self.wrong.append(f"{where} at {self.size}: " + "; ".join(bad[:4]))
            if FOLDER: open(f"{FOLDER}/wrong_{re.sub(r'[^a-z0-9]+', '_', where.lower())}_{self.size[0]}.png", "wb").write(self.ui.picture("ui_screenshot", window=self.name))

    def resize(self, size):
        self.size = size
        self.ui("ui_resize", window=self.name, width=size[0], height=size[1])


def sides(w, where):
    for side in ("Overview", "Links", "Map", "Details", "Work"):
        # The bar at the left has an Overview, a Map and a Work as well: the last one is of the record.
        hits = [e for e in w.elements(side) if e[1] in ("button", "tab") and re.sub('^" = "', "", e[2]).startswith(side) and e[4] > 230]
        if not hits: continue
        w.ui("ui_click", window=w.name, on=hits[0][0])
        for size in SIZES: w.resize(size); w.look(f"{where}, {side}")
        w.resize(SIZES[0])


def area(w, name):
    w.click(name)
    names = [e[2] for e in w.elements(" ") if e[1] == "button" and e[7] == 34 and e[4] > 230 and 80 < e[5] < 175]
    assert len(names) > 1, f"no tabs in {name}"
    for tab in names:
        tab = tab.replace(" (open)", "")
        w.tab(tab)
        for size in SIZES: w.resize(size); w.look(f"{name}, {tab}")
        w.resize(SIZES[0])
        # The first record of it, on all its sides.
        rows = [e for e in w.elements() if e[1] == "list item"]
        if rows:
            w.ui("ui_click", window=w.name, on=rows[0][0])
            sides(w, f"a record of {tab}")
            w.click(name)


def pages(w):
    for page in ("Overview", "Map", "Work", "Every command", "Settings"):
        w.click(page)
        for size in SIZES: w.resize(size); w.look(page)
        w.resize(SIZES[0])
    w.click("Accounting")
    for report in ("Profit and loss", "Balance sheet", "By month", "Cash flow", "Runway", "Open items", "Budget", "Trial balance", "Ledger"):
        w.click(report)
        for size in SIZES: w.resize(size); w.look(report)
        w.resize(SIZES[0])


def part(name):
    window = f"test_layout_{re.sub('[^a-z]', '', name.lower())}_{os.getpid()}"
    with Ui() as ui:
        ui("ui_start", window=window, command=[PROGRAM], env=[f"BUSINESS_SERVICE={SERVICE}", "BUSINESS_POLL=0"])
        w = Window(ui, window)
        try:
            w.resize(SIZES[0])
            pages(w) if name == "pages" else area(w, name)
        except Exception as e: w.wrong.append(f"{name}: {type(e).__name__} {str(e)[:300]}")
        finally: ui("ui_stop", window=window)
        return w.seen, w.wrong


with ThreadPoolExecutor(11) as pool: results = list(pool.map(part, ["pages", *AREAS]))
wrong = [x for _, list_ in results for x in list_]
print("\n".join(wrong) or "no text lies over another", f"\n{sum(n for n, _ in results)} looks, {len(wrong)} wrong")
sys.exit(bool(wrong))
