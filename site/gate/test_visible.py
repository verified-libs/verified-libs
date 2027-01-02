#!/usr/bin/env python3
"""site/gate/visible.py's MCP field check (the reviewer's ruling, 2026-12-17): a new entry under a key that is a
configuration's, adapter's or board's name is data, not a new field (release-34: a new timers library's cells under
timers.json/cells/<board>/adapter_app_timer); a new field inside an entry still is one. Exit 1 if a case is wrong."""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visible   # noqa: E402


def paths(d):
    named, out = set(), set()
    visible.names(d, named)
    visible.shape(d, "", out, frozenset(named))
    return out


def cell():
    return {"S1": {"text": "passed", "tone": "good"}, "S2": {"text": "passed", "tone": "good"}, "record": "r", "wait": 1}


OLD = {"kind": "timers", "boards": [{"id": "nucleo-g0b1re", "name": "NUCLEO-G0B1RE"}],
       "configs": [{"adapter": "adapter_multitimer", "name": "MultiTimer", "use": {"contract": {"C2a": {"class": "observed"}}}}],
       "cells": {"NUCLEO-G0B1RE": {"adapter_multitimer": cell()}}}
new = copy.deepcopy(OLD)   # a new library: its configuration and its cells on the board
new["configs"].append({"adapter": "adapter_app_timer", "name": "app_timer", "use": {"contract": {"C2a": {"class": "observed"}}}})
new["cells"]["NUCLEO-G0B1RE"]["adapter_app_timer"] = cell()
field = copy.deepcopy(OLD)   # a real new field inside an existing entry
field["cells"]["NUCLEO-G0B1RE"]["adapter_multitimer"]["lateness"] = 12
board = copy.deepcopy(OLD)   # a new board with the same cells
board["boards"].append({"id": "pico2", "name": "Pico 2"})
board["cells"]["Pico 2"] = {"adapter_multitimer": cell()}

bad = 0
for label, d, want in (("a new library's entries under its adapter's key: no new field", new, set()),
                       ("a new board's entries under its name: no new field", board, set()),
                       ("a new field inside an entry: a new field", field, {"/cells/*/*/lateness"})):
    got = paths(d) - paths(OLD)
    ok = got == want
    print(f"{'ok  ' if ok else 'FAIL'} {label}" + ("" if ok else f": {sorted(got)}"))
    bad += not ok
sys.exit(1 if bad else 0)
