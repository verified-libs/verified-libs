#!/usr/bin/env python3
"""kind_copies.py WTREE WT LIB KIND SHARED SCRATCH: each configuration's copies of a kind's shared records (the
descriptor's "shared DIR COPYDIR" entries: records/DIR/<file>.json holds every configuration; its cut per
configuration is configs/<id>/records/COPYDIR/<file>.json), made as CRaC's were (2026-12-18): the shared records in
the writers' tree, every copy of them and the library's old results out of it (a scratch tree), the writers once (their results then name the shared
records), lab/tools/model/shared_copies.py on that tree, and the library's cuts laid onto its worktree WT in place of its
old copies. WTREE: a joined tree (release.sh TREE_ONLY) holding LIB at WT's commit; SHARED: a directory holding
records/DIR/*.json (the records stage's output); SCRATCH: an empty directory for the writers' and the cut's output.
Prints each copy laid; exit 0, 2 on a failure. update.sh's place stage (tools-v1.21.21); kinds without "shared" have
nothing to do here."""
import glob
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kinds  # noqa: E402


def main(a):
    if len(a) != 6:
        sys.exit(__doc__)
    wtree, wt, lib, kind, shared, scratch = a
    d = kinds.descriptor(wt, kind)
    pairs = [v.split("\t") for v in d.get("shared", [])]
    if not pairs:
        return 0
    copydirs = [p[1] for p in pairs]
    for sdir, _ in pairs:
        src = sorted(glob.glob(os.path.join(shared, "records", sdir, "*.json")))
        if not src:
            print(f"kind_copies: no shared record in {shared}/records/{sdir}")
            return 2
        dst = os.path.join(wtree, "records", sdir)
        os.makedirs(dst, exist_ok=True)
        for f in src:
            shutil.copy(f, dst)
    # every copy of these shared records leaves the writers' tree (a scratch tree), every library's: a writer reads the
    # shared records only where no copy is left (write_configs_timers.py: the copies, or else the shared records); and
    # the library's old results, so that its new ones name the shared records
    for cd in copydirs:
        for c in glob.glob(os.path.join(wtree, "libs", "*", kind, "*", "configs", "*", "records", cd)) + \
                glob.glob(os.path.join(wtree, "kinds", kind, "ours", "configs", "*", "records", cd)):
            shutil.rmtree(c, ignore_errors=True)
    for u in kinds.units(wtree, lib, kind):
        for c in glob.glob(os.path.join(u, "configs", "*")):
            shutil.rmtree(os.path.join(c, "results"), ignore_errors=True)
    out1, out2 = os.path.join(scratch, "writers"), os.path.join(scratch, "copies")
    w = kinds.one(d, "writers")
    r = subprocess.run([sys.executable, "-I", os.path.join(wtree, "lab/tools/model/write_configs.py"), wtree, out1, "--kind", w],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"kind_copies: the writers failed: {(r.stdout + r.stderr).strip()[-400:]}")
        return 2
    for f in glob.glob(os.path.join(out1, "libs", lib, "**", "results", "*.json"), recursive=True):
        dst = os.path.join(wtree, os.path.relpath(f, out1))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(f, dst)
    # shared_copies.py as CRaC's copies were cut (no VL_PARTS/VL_TOOLS): its pins_kept() keeps the configuration's own pins
    # and those of no unit's repository, a wider list than the configuration's own (the reviewer, 2026-12-20, option (a);
    # lab/notes/2026-12-20-kind-copies-pins.md); every existing copy stays as written
    r = subprocess.run([sys.executable, "-I", os.path.join(wtree, "lab/tools/model/shared_copies.py"), wtree, out2],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"kind_copies: shared_copies.py failed: {(r.stdout + r.stderr).strip()[-400:]}")
        return 2
    cuts = [f for cd in copydirs for f in glob.glob(os.path.join(out2, "libs", lib, "*", "*", "configs", "*", "records", cd, "*.json"))]
    if not cuts:
        print(f"kind_copies: shared_copies.py cut nothing for {lib}")
        return 2
    for u in kinds.units(wt, lib, kind):   # the old copies leave the worktree; the new ones take their place
        for c in glob.glob(os.path.join(u, "configs", "*")):
            for cd in copydirs:
                shutil.rmtree(os.path.join(c, "records", cd), ignore_errors=True)
    for f in sorted(cuts):
        rel = os.path.relpath(f, out2)
        dst = os.path.join(wt, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(f, dst)
        print(rel)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
