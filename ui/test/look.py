#!/usr/bin/env python3
"""Opens the window off the screen, does the steps that are given, and keeps a picture after each `shot`.

    look.py PROGRAM FOLDER  click:LABEL  field:LABEL  type:TEXT  key:Cmd+K  shot:NAME  all
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib"), "testing"))
from blood_ui import Ui

WINDOW = f"test_business_{os.getpid()}"
program, folder, steps = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3:]
with Ui() as ui:
    ui("ui_start", window=WINDOW, command=[program], env=["BUSINESS_SERVICE=" + os.environ.get("BUSINESS_SERVICE", "test_business_app"), "BUSINESS_POLL=0"])
    try:
        for step in steps:
            do, _, what = step.partition(":")
            if do in ("click", "field"):
                role = "text field" if do == "field" else "button|tab|row|list item|option|switch|checkbox"
                hits = re.findall(rf'^(\w+)\s+(?:{role}) "(?:" = ")?{re.escape(what)}', ui("ui_elements", find=what), re.M)
                if not hits: sys.exit(f"no {what!r} in\n{ui('ui_elements')}")
                ui("ui_click", on=hits[0])
            elif do == "type": ui("ui_type", text=what)
            elif do == "key": ui("ui_key", keys=[what])
            elif do == "all": print(ui("ui_elements"))
            elif do == "shot": open(f"{folder}/{what}.png", "wb").write(ui.picture("ui_screenshot"))
            else: sys.exit(f"what is {step}?")
    finally: ui("ui_stop", window=WINDOW)
