#!/usr/bin/env python3
"""verifyline.py LOG RECORD: the verify line of RECORD (a path records/.../<dir>/<name>.json) in LOG, the output of a
series' verify script: the verdict "<dir>/<name>: MATCH|DIFFERS" with the lines under it (oneverify.sh and the kinds'
scripts, a board or set before the name; also with a longer path before it) or "<name>: MATCH|DIFFERS ..." (verify-build.sh, the bare
record name). Prints the line and exits 0, or prints nothing and exits 1 (the record is not checked). Used by
prove.sh and check-lib.sh (2026-12-09: before, only the first form was looked for, so every stress record of
verify-build.sh was "not checked").
verifyline.py --log DIR SERIES GROUP: the log file prove.sh writes for a series and a group of its records, one per
series and group (two series may share a group, e.g. stress/2026-12-02 and stress/2026-12-03-two-core: records/stress;
before, the second overwrote the first)."""
import os, re, sys


def find(log, rec):
    """the record's own line, in this order: a configuration's record (libs/.../configs/<id>/records/...) its
    configuration's line ("<id>/...", as costverify.sh and crcsizecheck.sh name a configuration's copy); then
    "<dir>/<name>" with any path before it (oneverify.sh and the kinds' scripts: "<board>/<adapter>", timersverify.sh
    "400/<board>/<adapter>"); then the bare "<name>" with nothing before it (verify-build.sh). A name after another
    directory is never taken: "nrf5340/adapter_x" is not the line of records/pools/samd20/adapter_x.json (tools-v1.4 to
    1.19: the bare name was taken after any path, so a board's record could get the first board's line)."""
    name = os.path.splitext(os.path.basename(rec))[0]
    full = os.path.basename(os.path.dirname(rec)) + "/" + name
    # the verdict stands first and alone (tools-v1.21.38), what belongs to it indented under it: joined to one line here
    # ("; " between), so that a ledger line and results.tsv say what they said before; where a build was kept is not it
    lines, own = [], False
    for l in open(log, errors="replace"):
        l = l.rstrip("\n")
        if re.match(r"^\S+: (MATCH|DIFFERS)", l):
            lines.append(l); own = True; first = True
        elif own and l.startswith("  ") and not re.match(r"^  (kept: |build kept in )", l):
            lines[-1] += ("  " if first else "; ") + l.strip(); first = False
        else:
            own = False
    m = re.search(r"/configs/([^/]+)/records/", rec)
    # (tools-v1.21.26) a dated record of a configuration (<series>-<YYYY-MM-DD>/<name>.json): first the line naming its
    # own directory and name; a copy of the same configuration and name (timers-sizes/<board>.json beside
    # timers-sizes-<date>/<board>.json) has its own line and is never its line
    if m and re.search(r"-20\d\d-\d\d-\d\d$", os.path.dirname(rec)):
        hit = [l for l in lines if re.match(r"^(\S*/)?" + re.escape(full) + r": ", l)]
        if hit:
            return hit[0]
    if m:
        # (tools-v1.21.27) never a dated record's line ("<id>/<series>-<date>/<name>"): a copy beside a dated record of the
        # same name (v0.9.0's timers-sizes/<board>.json beside v1.0.0's timers-sizes-<date>/<board>.json) took that line
        own = [l for l in lines if l.startswith(m.group(1) + "/") and re.match(r"^\S*/(" + re.escape(name) + r"): ", l)
               and not re.search(r"-20\d\d-\d\d-\d\d/" + re.escape(name) + r": ", l)]
        if own:
            return own[0]
    for pat in (r"^(\S*/)?" + re.escape(full) + r": ", r"^" + re.escape(name) + r": "):
        hit = [l for l in lines if re.match(pat, l)]
        if hit:
            return hit[0]
    return None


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
