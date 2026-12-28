#!/usr/bin/env python3
"""site/gate/history.py: a held ring-buffer unit's configuration names are held words, unless the unit is "held, was
shown" (shown in a release before: its names stay public; only its finding's words are held). Exit 1 if not."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import history   # noqa: E402

base = os.path.join(os.environ.get("TMPDIR") or os.path.expanduser("~/vl-scratch/tmp"))
os.makedirs(base, exist_ok=True)


def words(status):
    with tempfile.TemporaryDirectory(dir=base) as lab:
        os.makedirs(os.path.join(lab, "units"))
        os.makedirs(os.path.join(lab, "site"))
        with open(os.path.join(lab, "units/status.tsv"), "w") as f:
            f.write(f"rb/t\tring buffers\t-\tTcfg one (C);Tcfg two (C)\t{status}\t2099-01-01\tp\tTfindword\t-\tn\n")
        for n, w in (("embargo.txt", "Tembargoed\n"), ("held-names.txt", "tname\n"), ("session-names.txt", "Tsess\n")):
            open(os.path.join(lab, "site", n), "w").write(w)
        return {p.pattern for k, _, p in history.patterns(lab) if k == "held/embargo"}


held, was_shown = words("held"), words(history.WAS_SHOWN)
ok = (b"Tcfg\\ one\\ \\(C\\)" in held and b"Tfindword" in held
      and not any(b"Tcfg" in w for w in was_shown) and b"Tfindword" in was_shown and b"Tembargoed" in was_shown)
sys.exit(0 if ok else 1)
