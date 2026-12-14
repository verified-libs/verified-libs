#!/usr/bin/env python3
"""test_ownpins.py: ownpins.py on made-up units and a made-up lock file (the reviewer's ruling of 2026-12-14): a
configuration's own pins are the lock lines of its unit's repository; another library's pin that moved is reported,
never deciding; its own pin that moved, or its own library missing from the tree, decides; a row of the tools' own has
no pin of its own. Usage: python3 -I test_ownpins.py   exit 0: as expected"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ownpins
fails = 0


def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    fails += not cond


with tempfile.TemporaryDirectory() as t:
    def unit(lib, kind, unit, repo, configs):
        d = os.path.join(t, "libs", lib, kind, unit); os.makedirs(d)
        open(os.path.join(d, "unit.tsv"), "w").write("# unit\tkind\trepository\tconfigurations\tcomparison\n"
                                                    f"{kind}/{unit}\t{kind}\t{repo}\t{configs}\tshown\n")
    unit("alpha", "pools", "alpha-pool", "https://example.org/alpha.git", "adapter_alpha")
    unit("beta", "pools", "beta-pool", "https://example.org/beta", "adapter_beta,adapter_beta_locked")
    unit("beta", "timers", "beta-timer", "https://example.org/beta.git", "adapter_beta")
    lock = os.path.join(t, "libs.lock")
    open(lock, "w").write("# name url commit\nalpha https://example.org/alpha.git 1111\nalpha-head https://example.org/alpha 2222\n"
                          "beta https://example.org/beta.git 3333\ndep https://example.org/dep.git 4444\n")
    check("own pins: every lock line of the unit's repository (.git and a trailing form alike)",
          ownpins.own([t], "pools", "adapter_alpha", [lock]) == {"alpha", "alpha-head"})
    check("own pins: a unit of two configurations, either of them",
          ownpins.own([t], "pools", "adapter_beta_locked", [lock]) == {"beta"})
    check("own pins: the kind decides which unit (the same adapter name in another kind)",
          ownpins.own([t], "timers", "adapter_beta", [lock]) == {"beta"})
    check("own pins: no unit declares it (a row of the tools' own): None",
          ownpins.own([t], "pools", "adapter_ref", [lock]) is None)
    parts = os.path.join(t, "parts"); os.makedirs(os.path.join(parts, "branch"))
    os.rename(os.path.join(t, "libs"), os.path.join(parts, "branch", "libs"))
    check("own pins: units found in check-lib.sh's parts (<part>/libs/...)",
          ownpins.own([os.path.join(t, "none"), parts], "pools", "adapter_alpha", [lock]) == {"alpha", "alpha-head"})
    rec = ["alpha 1111", "alpha-head 2222", "beta 3333", "dep 4444"]
    own = {"alpha", "alpha-head"}
    bad, notes = ownpins.decide(["alpha 1111", "alpha-head 2222", "beta 9999", "dep 4444"], rec, own)
    check("decide: another library's pin moved: no fault, reported", not bad and any("other libraries or the tools'" in n for n in notes))
    bad, notes = ownpins.decide(["alpha 1111", "alpha-head 2222", "dep 5555"], rec, own)
    check("decide: a tools dependency moved and a library left the tree: no fault, both reported",
          not bad and len(notes) == 2)
    bad, notes = ownpins.decide(["alpha 1112", "alpha-head 2222", "beta 3333", "dep 4444"], rec, own)
    check("decide: its own pin moved: a fault naming it", bad and "alpha 1112" in bad[0])
    bad, notes = ownpins.decide(["beta 3333", "dep 4444"], rec, own)
    check("decide: its own library not in this tree: a fault", bad and "not pinned in this tree" in bad[0])
    bad, notes = ownpins.decide(["beta 9999"], rec, None)
    check("decide: a row of the tools' own: no fault, said so", not bad and any("tools' own" in n for n in notes))
print(f"test_ownpins: {fails} cases not as expected")
sys.exit(1 if fails else 0)
