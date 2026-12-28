#!/usr/bin/env python3
"""Write a wrap check run's results file (tsv) from its log, machine-read only.

Usage: python3 -I results.py LOG OUT.tsv HELD_OUT.tsv [key=value ...]
(keys: commit, image, flags for a log from before run.sh printed them; held_names=A,B; split=NAME:LIB,...)

From tools-v1.20.0 a results file is one library's, verify/wrap/results/<date>-<lib>-<arch>-<flavour>.tsv on its
branch, with the run's control rows (its gate's evidence). A run of several libraries (the Rust unit until
tools-v1.21.46) is split with split=NAME:LIB,... (a row's library column NAME goes to LIB's file) and OUT holding "{lib}"; every file gets the controls.
The log is what run.sh printed. Its "wrap meta:" lines (commit, image, flags)
give the run's source; for a log from before run.sh printed them, the same keys
are given as key=value arguments. Each configuration line becomes one row. The
held rows (the held control, and a held configuration, named "held: ...") go
to HELD_OUT (under verify/wrap/held, an embargo path), never to OUT. The run's gate line is required: without "gate met" or "gate NOT
met" the log is incomplete and no file is written. A line this script cannot
read stops it too, so no row is ever guessed.
A sanitizer run (FLAVOUR=asan, in the fast form or full) is a run kind of its own: its gate line is wrap.cpp's
"sanitizer gate met" (the controls it can reach caught, the sanitizer control by a sanitizer report), written to the
gate column as "sanitizer, fast form: met" (or "full"), and a configuration's verdict is "no sanitizer report", never
the wrap check's "pass"; the 2^32 crossings are the plain and i386 full runs'.
A control the fast form cannot reach is named by its own gate line ("gate: control: X is not reachable in the fast
form: left to the plain and i386 full runs"); its row's verdict is then "not reachable in the fast form (the plain and
i386 full runs)", taken from that line alone. A NOT CAUGHT that no such line names, under a gate that is met, stops
the script, as does a gate line that names no NOT CAUGHT row.
"""
import re
import sys

ROW = re.compile(
    r"^(?P<name>.+?)\s+cap\s+(?P<cap>\d+)\s+(?P<sweep>\S.*?)\s+(?P<starts>\d+) starts\s+"
    r"(?P<crossings>\d+) crossings at (?P<levels>\d+) levels\s+(?P<calls>\d+) calls\s+"
    r"(?P<bytes>\d+) bytes\s+(?P<verdict>pass|no sanitizer report|FAIL|NOT CAUGHT|caught)(?P<fast> \(fast\))?$")
ABN = re.compile(
    r"^(?P<name>.+?)\s+cap\s+(?P<cap>\d+)\s+ended abnormally \((?P<how>signal|exit) (?P<code>\d+)\) in (?P<phase>.+?) "
    r"at write count (?P<w>\d+), read count (?P<r>\d+)\s+(?P<verdict>FAIL|sanitizer report|caught)$")
BANNER = re.compile(r"^wrap check: set (?P<set>\S+), RB_SLOTS=(?P<slots>\d+), (?P<arch>\S+), (?P<flavour>[a-z]+)(?P<fast>, fast)?$")
FLAVOUR_FLAGS = {"plain": "-O2", "asan": "-O1 -fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer"}
UNREACH = re.compile(r"^gate: (?P<name>.+?) is not reachable in the fast form: left to the plain and i386 full runs$")
UNREACH_VERDICT = "not reachable in the fast form (the plain and i386 full runs)"
COLS = ["library", "configuration", "cap", "sweep", "levels", "crossings", "starts", "calls", "bytes", "verdict",
        "set", "arch", "flags", "image", "commit", "gate"]


def die(msg):
    sys.stderr.write("results.py: %s\n" % msg)
    sys.exit(2)


def main():
    if len(sys.argv) < 4:
        die("usage: results.py LOG OUT.tsv HELD_OUT.tsv [key=value ...]")
    log, out, held_out = sys.argv[1:4]
    meta = {}
    for kv in sys.argv[4:]:
        k, sep, v = kv.partition("=")
        if not sep:
            die("argument %r is not key=value" % kv)
        meta[k] = v
    banner, gate, rows, held, other, unreach = None, None, [], [], 0, set()
    # held_names=A,B: rows whose name starts with one of these are held too (a log from before their rows were
    # named "held: ")
    held_names = [h for h in meta.pop("held_names", "").split(",") if h]
    with open(log, encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f]
    for l in lines:
        m = UNREACH.match(l)
        if m:
            unreach.add(m.group("name"))
            continue
        if l.startswith("hostify: ") or l.startswith("    first: ") or l.startswith("gate: ") or l.startswith("rc="):
            continue
        if l.startswith("wrap meta: "):
            k, _, v = l[len("wrap meta: "):].partition("=")
            meta.setdefault(k, v)
            continue
        m = BANNER.match(l)
        if m:
            banner = m.groupdict()
            continue
        if banner is None:
            continue   # the build's output (a library's #warning, a note) comes before the banner line
        if l.startswith("gate met"):
            gate = "met"
            continue
        if l.startswith("gate NOT met"):
            gate = "NOT met"
            continue
        # a sanitizer run (FLAVOUR=asan): a run kind of its own, with a gate of its own (wrap.cpp)
        if l.startswith("sanitizer gate met") or l.startswith("sanitizer gate NOT met"):
            gate = "sanitizer, %s: %s" % ("fast form" if banner["fast"] else "full", "met" if " gate met" in l else "NOT met")
            continue
        m = ROW.match(l) or ABN.match(l)
        if not m:
            # a sanitizer's report (a child's stderr, between the rows) is kept in the log only;
            # the child it stopped has its own "ended abnormally" row. Anything else stops the script.
            if banner and banner["flavour"] == "asan":
                other += 1
                continue
            die("line not read: %r" % l)
        d = m.groupdict()
        name = d["name"]
        if "sweep" not in d:
            d.update(sweep="ended abnormally (%s %s) in %s" % (d["how"], d["code"], d["phase"]),
                     levels="", crossings="", starts="", calls="", bytes=d["w"])
        if d.get("fast"):
            d["verdict"] += " (fast)"
        if name.startswith("held control: ") or name.startswith("held: ") or any(name.startswith(h) for h in held_names):
            held.append((name, d))
            continue
        rows.append((name, d))
    if banner is None:
        die("no banner line")
    if gate is None:
        die("no gate line: the log is incomplete")
    if banner["fast"] and banner["flavour"] != "asan":
        die("a fast run has no 2^32 crossings and no results file (a sanitizer run is a kind of its own)")
    if banner["flavour"] == "asan" and not gate.startswith("sanitizer"):
        die("a sanitizer build without a sanitizer gate line: run it again at a tree whose wrap.cpp writes one")
    meta.setdefault("flags", ("-m32 " if banner["arch"] == "i386" else "") + FLAVOUR_FLAGS[banner["flavour"]])
    for k in ("commit", "image"):
        if not meta.get(k):
            die("no %s: give %s=... for a log from before run.sh printed it" % (k, k))
    # the controls the fast form cannot reach: their verdict from the gate's own lines, nothing else
    seen = set()
    for name, d in rows + held:
        if name in unreach:
            if d["verdict"] != "NOT CAUGHT (fast)":
                die("the gate names %r as not reachable, but its row says %r" % (name, d["verdict"]))
            d["verdict"] = UNREACH_VERDICT
            seen.add(name)
        elif d["verdict"].startswith("NOT CAUGHT") and gate.endswith(": met"):
            die("%r is NOT CAUGHT under a gate that is met, and no gate line names it as not reachable" % name)
    if unreach - seen:
        die("the gate names as not reachable what has no row: %s" % ", ".join(sorted(unreach - seen)))

    def write(path, items):
        with open(path, "w", encoding="utf-8") as f:
            f.write("# wrap check results, machine-written by verify/wrap/results.py from %s\n" % log.rsplit("/", 1)[-1])
            f.write("\t".join(COLS) + "\n")
            for name, d in items:
                if name.startswith("control: "):
                    lib, cfg = "control", name[len("control: "):]
                elif name.startswith("held control: "):
                    lib, cfg = "held control", name[len("held control: "):]
                elif name.startswith("held: "):
                    lib, _, cfg = name[len("held: "):].partition(" ")
                elif any(name.startswith(h) for h in held_names):
                    lib, _, cfg = name.partition(" ")
                else:
                    lib, _, cfg = name.partition(" ")
                vals = [lib, cfg, d["cap"], d["sweep"], d["levels"], d["crossings"], d["starts"], d["calls"], d["bytes"],
                        d["verdict"], banner["set"], banner["arch"], meta["flags"], meta["image"], meta["commit"], gate]
                if any("\t" in v or "\n" in v for v in vals):
                    die("a field holds a tab or newline: %r" % name)
                f.write("\t".join(vals) + "\n")

    split = [s.partition(":") for s in meta.pop("split", "").split(",") if s]
    if split:
        if "{lib}" not in out:
            die("split= needs OUT with {lib}")
        names = {n: l for n, _, l in split}
        stray = [n for n, _ in rows if not n.startswith("control: ") and n.partition(" ")[0] not in names]
        if stray:
            die("split=: rows of no library named: %s" % ", ".join(stray[:3]))
        for lib in sorted(set(names.values())):
            write(out.replace("{lib}", lib), [(n, d) for n, d in rows
                                              if n.startswith("control: ") or names.get(n.partition(" ")[0]) == lib])
    else:
        write(out, rows)
    write(held_out, held)
    lib_rows = [n for n, _ in rows if not n.startswith("control: ")]
    print("%s: %d configurations, %d controls, gate %s; %s: %d; sanitizer report lines left in the log: %d"
          % (out, len(lib_rows), len(rows) - len(lib_rows), gate, held_out, len(held), other))


if __name__ == "__main__":
    main()
