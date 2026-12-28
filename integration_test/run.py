"""The demo company, many writers at once, and a server that is killed while it writes. See README.md."""
import contextlib, fcntl, pathlib, shutil, signal, sqlite3, subprocess, sys, threading, time

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "compatibility_test"))
import compare  # noqa: E402

NAME = compare.BLOOD
DATA = compare.VAR / NAME
FILE = DATA / "integration.sqlite"
SOCKET = compare.VAR / "sockets/local" / NAME / "rpc_bin.sock"
SERVER = f"{REPO}/target/blood_business --server {NAME} {FILE}"
WRITERS, ROWS, INVOICES = 16, 1600, 160
since = time.time()


def proc(*args):
    subprocess.run(["hero_proc", "-q", *args], check=True, stdout=subprocess.DEVNULL)


def ask(domain, method, **params):
    got = compare.Call(NAME).raw(domain, method, params)
    if "error" in got:
        raise RuntimeError(f"{method}: {got['error']['message']}")
    return got["result"]


def must(true, text):
    if not true:
        raise RuntimeError(text)


def took(text):
    global since
    print(f"   {text}: {round((time.time() - since) * 1000)} ms", flush=True)
    since = time.time()


def answers():
    for _ in range(200):
        if SOCKET.exists() and compare.Call(NAME).raw("system", "system_health", {}).get("result") == "ok":
            return
        time.sleep(0.05)
    raise RuntimeError("the server does not answer: hero_proc service logs " + NAME)


def at_once(n, do):
    """do(i) for each i below n, by all writers. Gives what was answered, and what failed."""
    good, bad, lock, todo = [], [], threading.Lock(), iter(range(n))

    def work():
        while True:
            with lock:
                i = next(todo, None)
            if i is None:
                return
            try:
                x = do(i)
                with lock:
                    good.append(x)
            except Exception as e:
                with lock:
                    bad.append(f"{type(e).__name__}: {e}")

    all_ = [threading.Thread(target=work) for _ in range(WRITERS)]
    [t.start() for t in all_]
    [t.join() for t in all_]
    return good, bad


def note(i):
    return ask("notes", "note_set", data={"title": f"test_{i}", "body": "x" * 200})


def balanced(book):
    rows = ask("accounting", "report_trial_balance", req={"book_sid": book, "to": 1798675200})
    total = sum((-1 if r["closing"]["negative"] else 1) * r["closing"]["amount"][1] for r in rows)
    must(rows and total == 0, f"the books are off by {total}")


def steps():
    print("1. hero_proc starts the server")
    proc("service", "add", NAME, "--description", "test of blood_business, taken out after it")
    proc("service", "add-job", NAME, "server", "--exec", f"exec {SERVER}", "--restart", "on-failure", "--restart-delay", "100")
    proc("service", "start", NAME)
    answers()
    took("started")

    print("2. the demo company, with its books")
    made = ask("system", "system_demo_load")
    book = made["book_sid"]
    must(made["entries_posted"] == 114, f"{made['entries_posted']} entries, not 114")
    balanced(book)
    took("114 entries booked, and in balance")

    print(f"3. {WRITERS} writers at once")
    good, bad = at_once(ROWS, note)
    must(not bad, f"{len(bad)} rows refused: {bad[:1]}")
    must(len(set(good)) == ROWS, "two rows have the same sid")
    took(f"{ROWS} rows")
    day = 1795564800  # 25 November 2026

    def sell(i):
        eur = lambda v: ["eur", v * 1000000]
        lines = [{"description": "test", "quantity": 1.0, "unit_price": eur(100), "amount": eur(100), "tax_pct": 21.0}]
        inv = ask("finance", "invoice_save", invoice={"number": f"TEST-{i}", "kind": "sales", "status": "draft", "company_sid": "0005", "issue_date": day, "due_date": day, "lines": lines, "subtotal": eur(100), "tax": eur(21), "total": eur(121), "paid": eur(0)})
        ask("finance", "invoice_post", req={"sid": inv["sid"], "book_sid": book})
        ask("finance", "invoice_payment_record", req={"sid": inv["sid"], "amount": eur(121), "date": day, "bank_account_sid": "", "reference": f"TEST-{i}"})

    good, bad = at_once(INVOICES, sell)
    must(not bad, f"{len(bad)} invoices refused: {bad[:1]}")
    journals = {j["sid"]: j["code"] for j in ask("accounting", "journal_list_full")}
    numbers = {}
    for e in ask("accounting", "journal_entry_list_full"):
        if e["number"]:
            head, _, nr = e["number"].rpartition("/") if "/" in e["number"] else e["number"].rpartition("-")
            numbers.setdefault((journals[e["journal_sid"]], head), []).append(int(nr))
    for (code, head), has in numbers.items():
        must(sorted(has) == list(range(1, len(has) + 1)), f"journal {code}: {head} has a gap, or a number twice")
    balanced(book)
    took(f"{INVOICES} invoices sent, booked and paid; numbers without a gap, and in balance")

    print("4. the server is killed while it writes, and hero_proc starts it again")

    def kill():
        time.sleep(0.5)
        subprocess.run(["pkill", "-9", "-xf", "--", SERVER], check=True)

    k = threading.Thread(target=kill)
    k.start()
    good, bad = at_once(ROWS, note)
    k.join()
    must(bad, "every row was answered: the server was killed too late to show anything")
    answers()
    there = set(ask("notes", "note_list"))
    must(set(good) <= there, f"{len(set(good) - there)} answered rows are gone")
    balanced(book)
    took(f"{len(good)} answered rows are there, {len(bad)} calls got no answer")

    print("5. the file")
    count = lambda: sum(k["count"] for k in ask("system", "system_counts"))
    before = count()
    must(ask("system", "system_reindex") > 0 and count() == before, "the index was made anew, and the number of rows changed")
    proc("service", "stop", NAME)
    for _ in range(100):
        if not SOCKET.exists():
            break
        time.sleep(0.05)
    must(not SOCKET.exists(), "the server did not stop by itself: its socket is still there")
    with contextlib.closing(sqlite3.connect(FILE)) as db:
        said = db.execute("PRAGMA integrity_check").fetchone()[0]
    must(said == "ok", said)
    took("stopped, and the SQLite of C finds the file whole")


def clean():
    if subprocess.run(["hero_proc", "service", "status", NAME], capture_output=True).returncode == 0:
        with contextlib.suppress(subprocess.CalledProcessError):
            proc("service", "stop", NAME)
        proc("service", "remove", NAME)
    if DATA.is_dir():
        shutil.rmtree(DATA)


compare.WORK.mkdir(exist_ok=True)
lock = open(compare.WORK / "lock", "w")  # compare.py uses the same socket
fcntl.flock(lock, fcntl.LOCK_EX)
since = time.time()
clean()
DATA.mkdir()
try:
    steps()
    print("all good")
except (RuntimeError, OSError, subprocess.CalledProcessError) as e:
    sys.exit(f"WRONG: {e}")
finally:
    clean()
