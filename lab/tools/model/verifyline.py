#!/usr/bin/env python3
"""verifyline.py LOG RECORD: the verify line of RECORD (a path records/.../<dir>/<name>.json) in LOG, the output of a
series' verify script: the first line "<dir>/<name>: MATCH|DIFFERS ..." (oneverify.sh and the kinds' scripts, a board
or set before the name; also with a longer path before it) or "<name>: MATCH|DIFFERS ..." (verify-build.sh, the bare
record name). Prints the line and exits 0, or prints nothing and exits 1 (the record is not checked). Used by
prove.sh and check-lib.sh (2026-12-09: before, only the first form was looked for, so every stress record of
verify-build.sh was "not checked").
verifyline.py --log DIR SERIES GROUP: the log file prove.sh writes for a series and a group of its records, one per
series and group (two series may share a group, e.g. stress/2026-12-02 and stress/2026-12-03-two-core: records/stress;
before, the second overwrote the first)."""
import os, re, sys


def find(log, rec):
    name = os.path.splitext(os.path.basename(rec))[0]
    full = os.path.basename(os.path.dirname(rec)) + "/" + name
    pat = re.compile(r"^(\S*/)?(" + re.escape(full) + "|" + re.escape(name) + r"): (MATCH|DIFFERS)")
    lines = [l.rstrip("\n") for l in open(log, errors="replace") if pat.match(l)]
    # a configuration's record (libs/.../configs/<id>/records/...): its configuration's own line first, where the
    # script names it ("<id>/...", as costverify.sh and crcsizecheck.sh name a configuration's copy), so that another
    # configuration's line of the same board or core is never taken
    m = re.search(r"/configs/([^/]+)/records/", rec)
    if m:
        own = [l for l in lines if l.startswith(m.group(1) + "/")]
        if own:
            return own[0]
    return lines[0] if lines else None


def log_path(d, series, group):
    return os.path.join(d, "verify-" + series.replace("/", "_") + "-" + group.replace("/", "_") + ".log")


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--log":
        print(log_path(*sys.argv[2:]))
        sys.exit(0)
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    l = find(sys.argv[1], sys.argv[2])
    if l is None:
        sys.exit(1)
    print(l)
