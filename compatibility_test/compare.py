#!/usr/bin/env python3
"""The same calls to the real Rust hero_business and to the Blood one, and the answers side by side.

    compare.py [--demo | --back] [--show] [DOMAIN...]
    compare.py --corpus      make server/corpus.bin again: the rows of hero_business/data, as Rust stores them

steps/<domain>.py has `def steps(c)`: `c("deal_move", req={...})` calls, writes the answer down, and gives
it back (an error is given back as None). Without --demo both start empty. With --demo Rust first fills
itself with the demo company, and Blood starts on a copy of that file: steps/<domain>.py then has `demo(c)`.
--back is the same with a file that Blood made: so each reads what the other wrote.
Both run at their standard sockets, and are called as JSON through hero_router. One run at a time.
"""
import contextlib, fcntl, importlib.util, json, os, pathlib, shutil, signal, socket, sqlite3, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
HOME = pathlib.Path.home()
VAR = HOME / "hero/var"
WORK = VAR / "test_blood_business"
ROUTER = VAR / "sockets/local/hero_router/rpc.sock"
RUST, BLOOD = "hero_business", "test_hero_business_blood"
LAB = shutil.which("lab") or str(HOME / ".local/bin/lab")


class Call:
    """One service, and what it answered."""

    def __init__(self, service):
        self.service, self.log, self.start = service, [], time.time()

    def raw(self, domain, method, params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(300)
            s.connect(str(ROUTER))
            s.sendall(f"POST /local/{self.service}/api/{domain}/rpc HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode() + body)
            got = b""
            while part := s.recv(1 << 20):
                got += part
        head, _, text = got.partition(b"\r\n\r\n")
        if b"chunked" in head.lower():
            out, rest = b"", text
            while rest:
                size, _, rest = rest.partition(b"\r\n")
                n = int(size, 16)
                if n == 0:
                    break
                out, rest = out + rest[:n], rest[n + 2:]
            text = out
        try:
            return json.loads(text)
        except ValueError:
            return {"error": {"code": 0, "message": (head.split(b"\r\n")[0] + b" " + text[:300]).decode(errors="replace")}}

    def __call__(self, method, domain=None, **params):
        answer = self.raw(domain or DOMAIN_OF[method] or sys.exit(f"{method} is of two domains: say domain="), method, params)
        said = answer.get("result") if "error" not in answer else {"error": answer["error"]}
        self.log.append((method, params, self.plain(said)))
        return None if "error" in answer else answer.get("result")

    def plain(self, x):
        """Without what differs by nature: the time of the run, and the name of the service."""
        if isinstance(x, dict):
            return {k: self.plain(v) for k, v in sorted(x.items())}
        if isinstance(x, list):
            return [self.plain(v) for v in x]
        if isinstance(x, bool) or x is None:
            return x
        if isinstance(x, int) and abs(x - time.time()) < 600:
            return "NOW"
        if isinstance(x, str):
            if x.isdigit() and len(x) == 10 and abs(int(x) - time.time()) < 600:
                return "NOW"
            return x.replace(BLOOD, RUST)
        return x


def domains():
    """Which domain a method is of, from the contract."""
    out = {}
    listed = subprocess.run([str(HOME / "hero/code/blood_oschema/target/bin/oschema"), "ids", str(REPO / "services/hero_business/oschemas"), "hero_business"], capture_output=True, text=True, check=True).stdout
    for line in listed.splitlines():
        _, domain, method = line.split(" ")[0].split("/")
        # `apply` and a few more are methods of two domains: then a step says which, with domain=.
        out[method] = "" if method in out else domain
    return out


def start(service, command, log, **env):
    p = subprocess.Popen(command, env={**os.environ, **env}, stdout=open(log, "wb"), stderr=subprocess.STDOUT, cwd=REPO)
    for _ in range(300):
        if p.poll() is not None:
            sys.exit(f"{service} stopped at once:\n" + pathlib.Path(log).read_text(errors="replace")[-1500:])
        if Call(service).raw("system", "system_health", {}).get("result") == "ok":
            return p
        time.sleep(0.1)
    p.kill()
    sys.exit(f"{service} does not answer: see {log}")


def stop(p):
    p.send_signal(signal.SIGTERM)
    try:
        p.wait(20)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()


def module(domain):
    spec = importlib.util.spec_from_file_location(domain, HERE / "steps" / f"{domain}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def difference(a, b, at=""):
    """The first places where two answers differ."""
    if type(a) != type(b):
        return [f"{at}: rust {json.dumps(a)[:200]} | blood {json.dumps(b)[:200]}"]
    if isinstance(a, dict):
        return [d for k in sorted(set(a) | set(b)) for d in (difference(a[k], b[k], f"{at}.{k}") if k in a and k in b else [f"{at}.{k}: only in {'rust' if k in a else 'blood'}: {json.dumps(a.get(k, b.get(k)))[:200]}"])]
    if isinstance(a, list):
        if len(a) != len(b):
            return [f"{at}: rust has {len(a)}, blood {len(b)}: {json.dumps(a)[:300]} | {json.dumps(b)[:300]}"]
        return [d for i in range(len(a)) for d in difference(a[i], b[i], f"{at}[{i}]")]
    return [] if a == b else [f"{at}: rust {json.dumps(a)[:300]} | blood {json.dumps(b)[:300]}"]


def corpus(judge):
    """Each row as kind, sid and value, each after its length in 4 bytes. `server/demo.blood` reads it."""
    file = WORK / "corpus.sqlite"
    for old in WORK.glob("corpus.sqlite*"):
        old.unlink()
    j = start(RUST, [judge, "--server", "--demo"], WORK / "rust.log", JUDGE_FILE=str(file))
    stop(j)
    out, n = b"", 0
    with contextlib.closing(sqlite3.connect(file)) as db:
        for key, value in db.execute("SELECT key, value FROM osis_kv WHERE db = 0 ORDER BY key"):
            head, _, sid = key.rpartition(":")
            if not head.startswith(f"osis:{RUST}:") or sid == "_seq":
                continue
            for part in (head.split(":")[2].encode(), sid.encode(), bytes(value)):
                out += len(part).to_bytes(4, "little") + part
            n += 1
    (REPO / "server/corpus.bin").write_bytes(out)
    print(f"server/corpus.bin: {n} rows, {len(out)} bytes")


def main():
    global DOMAIN_OF
    args = sys.argv[1:]
    back, show = "--back" in args, "--show" in args
    demo = back or "--demo" in args
    wanted = [a for a in args if not a.startswith("-")] or sorted(p.stem for p in (HERE / "steps").glob("*.py"))
    DOMAIN_OF = domains()
    kind = "demo" if demo else "steps"
    mods = [(d, getattr(module(d), kind, None)) for d in wanted]
    mods = [(d, f) for d, f in mods if f]
    WORK.mkdir(exist_ok=True)
    lock = open(WORK / "lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    judge = subprocess.run([LAB, "builder", "target-dir"], capture_output=True, text=True, check=True).stdout.strip() + "/release/business_judge"
    if (VAR / "sockets/local" / RUST / "rpc_bin.sock").exists() and Call(RUST).raw("system", "system_health", {}).get("result") == "ok":
        sys.exit("a hero_business is running on this Hero: stop it first, the judge needs its name")
    if "--corpus" in args:
        return corpus(judge)
    wrong = calls = 0
    keep = WORK / ("demo_of_blood.sqlite" if back else "demo.sqlite")
    ours = lambda file: [str(REPO / "target/blood_business"), "--server", BLOOD, str(file)]
    if back:
        keep.unlink(missing_ok=True)  # another build may write another file
    if demo and not keep.exists():
        for old in WORK.glob("making.sqlite*"):  # of a run that broke off
            old.unlink()
        file = WORK / "making.sqlite"
        j = start(BLOOD, ours(file), WORK / "blood.log") if back else start(RUST, [judge, "--server"], WORK / "rust.log", JUDGE_FILE=str(file))
        made = Call(BLOOD if back else RUST).raw("system", "system_demo_load", {})
        stop(j)
        if "error" in made:
            sys.exit(f"the demo company: {made['error']}")
        with contextlib.closing(sqlite3.connect(WORK / "making.sqlite")) as db:
            db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        (WORK / "making.sqlite").rename(keep)
    for d, f in mods:
        logs = {}
        files = {s: WORK / f"{s}.sqlite" for s in (RUST, BLOOD)}
        for file in files.values():
            for old in WORK.glob(file.name + "*"):
                old.unlink()
            if demo:
                shutil.copy(keep, file)
        ps = [start(RUST, [judge, "--server"], WORK / "rust.log", JUDGE_FILE=str(files[RUST])), start(BLOOD, ours(files[BLOOD]), WORK / "blood.log")]
        try:
            for s in (RUST, BLOOD):
                c = Call(s)
                try:
                    f(c)
                except Exception as e:  # a step that needed the answer of a call that failed
                    c.log.append(("(the steps broke off)", {}, f"{type(e).__name__}: {e}"))
                logs[s] = c.log
        finally:
            for p in ps:
                stop(p)
        bad = 0
        for i in range(max(len(logs[RUST]), len(logs[BLOOD]))):
            a = logs[RUST][i] if i < len(logs[RUST]) else ("(nothing)", {}, None)
            b = logs[BLOOD][i] if i < len(logs[BLOOD]) else ("(nothing)", {}, None)
            diff = difference(a[2], b[2]) if a[0] == b[0] else [f"rust called {a[0]}, blood {b[0]}"]
            if show:
                print(f"  {a[0]} {json.dumps(a[1])[:160]}\n      {json.dumps(a[2])[:400]}")
            if diff:
                bad += 1
                print(f"WRONG {d} {i + 1} {a[0]} {json.dumps(a[1])[:300]}")
                for x in diff[:6]:
                    print(f"      {x}")
        broke = [x for x in logs[RUST] if x[0].startswith("(")]
        for x in broke:
            print(f"WRONG {d}: with Rust {x[0]} {x[2]}")
        # Parameters of a wrong form are refused by both, so such a call compares nothing: the list is wrong.
        for x in logs[RUST]:
            if isinstance(x[2], dict) and str(x[2].get("error", {}).get("message", "") if isinstance(x[2].get("error"), dict) else "").startswith("invalid params for"):
                broke.append(x)
                print(f"WRONG {d}: this step compares nothing: {x[0]}: {x[2]['error']['message']}")
        n = len(logs[RUST])
        said_no = sum(1 for x in logs[RUST] if isinstance(x[2], dict) and set(x[2]) == {"error"})
        print(f"{d} ({'back' if back else kind}): {n} calls, {bad} different; Rust refused {said_no} of them")
        wrong, calls = wrong + bad + len(broke), calls + n
    print(f"{calls} calls, {wrong} wrong")
    sys.exit(1 if wrong or not calls else 0)


if __name__ == "__main__":
    main()
