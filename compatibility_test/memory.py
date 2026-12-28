#!/usr/bin/env python3
"""How much memory this service uses, and the Rust one with the same work. About a minute.

own:   memory that only this process has and that cannot be read back from a file, also when it is swapped out
total: RSS, what hero_proc shows: with the program itself and the pages of the database
"""
import concurrent.futures, fcntl, subprocess, sys

import compare
from compare import BLOOD, REPO, RUST, WORK, Call


def look(pid):
    n = {}
    for line in open(f"/proc/{pid}/smaps_rollup"):
        w = line.split()
        if len(w) > 1 and w[1].isdigit():
            n[w[0]] = int(w[1]) / 1024
    return n["Private_Dirty:"] + n["Swap:"], n["Rss:"]


def note(service, i):
    got = Call(service).raw("notes", "note_set", {"data": {"title": f"test_{i}", "body": "x" * 200}})
    if "error" in got:
        sys.exit(got["error"]["message"])


def read_all(service):
    for d, m in (("accounting", "journal_entry_list_full"), ("notes", "note_list_full"), ("crm", "company_list_full"), ("hr", "payslip_list_full")) * 10:
        Call(service).raw(d, m, {})


def work(service, p):
    said = [("started, nothing asked", look(p.pid))]
    made = Call(service).raw("system", "system_demo_load", {})
    if "error" in made:
        sys.exit(made["error"]["message"])
    said.append(("the demo company made", look(p.pid)))
    with concurrent.futures.ThreadPoolExecutor(16) as pool:
        list(pool.map(lambda i: note(service, i), range(4000)))
        said.append(("4000 notes by 16 writers", look(p.pid)))
        list(pool.map(lambda _: read_all(service), range(16)))
    said.append(("16 readers of whole tables", look(p.pid)))
    return said


def main():
    WORK.mkdir(exist_ok=True)
    lock = open(WORK / "lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    judge = subprocess.run([compare.LAB, "builder", "target-dir"], capture_output=True, text=True, check=True).stdout.strip() + "/release/business_judge"
    if Call(RUST).raw("system", "system_health", {}).get("result") == "ok":
        sys.exit("a hero_business is running on this Hero: stop it first")
    out = {}
    for service in (BLOOD, RUST):
        file = WORK / f"memory_{service}.sqlite"
        for old in WORK.glob(file.name + "*"):
            old.unlink()
        command = [str(REPO / "target/blood_business"), "--server", BLOOD, str(file)] if service == BLOOD else [judge, "--server"]
        p = compare.start(service, command, WORK / "memory.log", JUDGE_FILE=str(file))
        try:
            out[service] = work(service, p)
        finally:
            compare.stop(p)
    print(f"{'MB':28} {'Blood own':>10} {'total':>7} {'Rust own':>10} {'total':>7}")
    for (what, b), (_, r) in zip(out[BLOOD], out[RUST]):
        print(f"{what:28} {b[0]:10.1f} {b[1]:7.1f} {r[0]:10.1f} {r[1]:7.1f}")


main()
