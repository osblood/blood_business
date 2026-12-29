#!/usr/bin/env python3
"""An empty server for the window to work on: `demo.py up [NAME [PROGRAM]]`, `demo.py down [NAME]`. Not the data of this Hero.

It runs under hero_proc as test_business_app, or as NAME, which starts with test_; at its standard socket, on
a file of its own. The window itself fills it with the demo company. PROGRAM: another server, that of the planner.
"""
import pathlib, shutil, socket, subprocess, sys, time

REPO = pathlib.Path(__file__).resolve().parents[2]
VAR = pathlib.Path.home() / "hero/var"
NAME = sys.argv[2] if len(sys.argv) > 2 else "test_business_app"
PROGRAM = sys.argv[3] if len(sys.argv) > 3 else f"{REPO}/target/blood_business"
assert NAME.startswith("test_"), "a test server is called test_..."
DATA = VAR / NAME
SOCKET = VAR / "sockets/local" / NAME / "rpc_bin.sock"


def proc(*args, check=True):
    subprocess.run(["hero_proc", "-q", *args], check=check, stdout=subprocess.DEVNULL, stderr=None if check else subprocess.DEVNULL)


def answers():
    """Whether it says what it is: a message is its length in 4 bytes, and 0x2f asks for that."""
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(2)
        try:
            s.connect(str(SOCKET))
            s.sendall(b"\1\0\0\0\x2f")
            return len(s.recv(64)) > 6
        except OSError: return False


def up():
    down()
    DATA.mkdir(parents=True)
    proc("service", "add", NAME, "--description", "test of the window of blood_business, taken out after it")
    proc("service", "add-job", NAME, "server", "--exec", f"exec {PROGRAM} --server {NAME} {DATA}/window.sqlite", "--restart", "on-failure")
    proc("service", "start", NAME)
    for _ in range(200):
        if answers(): return
        time.sleep(0.05)
    raise RuntimeError(f"the server does not answer: hero_proc service logs {NAME}")


def down():
    proc("service", "stop", NAME, check=False)
    proc("service", "remove", NAME, check=False)
    shutil.rmtree(DATA, ignore_errors=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["up"]: up()
    elif sys.argv[1:2] == ["down"]: down()
    else: sys.exit(__doc__)
