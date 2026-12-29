#!/usr/bin/env python3
"""How long each page takes until nothing moves in it any more. One second is the most the tool waits: such a page never rests."""
import os, sys, time
sys.path.insert(0, os.path.join(os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib"), "testing"))
from blood_ui import Ui
with Ui() as ui:
    name = f"test_quiet_{os.getpid()}"
    ui("ui_start", window=name, command=[os.path.abspath(sys.argv[1])], env=["BUSINESS_SERVICE=" + os.environ.get("BUSINESS_SERVICE", "test_business_app"), "BUSINESS_POLL=0"])
    try:
        for page in ("Overview", "Settings", "Every command", "Work", "Map", "People", "Calendar", "Accounting"):
            i = [l.split()[0] for l in ui("ui_elements", find=page).splitlines() if f' button "{page}' in l][0]
            ui("ui_click", on=i)
            time.sleep(0.5)
            t = time.time(); ui("ui_resize", window=name, width=1100, height=701); print(page, round(time.time() - t, 2))
    finally: ui("ui_stop", window=name)
