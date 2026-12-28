"""`system_demo_load` in an empty store: every row of every type must be what Rust makes."""
import re, pathlib


def every_row(c):
    types = pathlib.Path(__file__).resolve().parents[2] / "server/gen"
    for f in sorted(types.glob("*_rows.blood")):
        for m in sorted(set(re.findall(r"fn (\w+_list_full)\(", f.read_text()))):
            c(m, domain=f.name[: -len("_rows.blood")])


def steps(c):
    c("system_demo_load")
    c("system_demo_load")
    c("system_counts")
    every_row(c)
    c("system_reindex")
    c("system_reset")
    c("system_counts")
    c("system_demo_load")


def demo(c):
    every_row(c)
    # The next sid of a type is in the file too.
    c("invoice_save", invoice={"number": "NEXT", "kind": "sales", "status": "draft", "company_sid": "0005", "issue_date": 1795564800, "due_date": 1795564800, "lines": [], "subtotal": ["eur", 0], "tax": ["eur", 0], "total": ["eur", 0], "paid": ["eur", 0]})
    c("note_set", data={"title": "next", "body": "x"})
    c("system_reindex")
