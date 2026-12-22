#!/usr/bin/env python3
"""The release gate's ground step: the release tree's own lab/tools/ground.py, run on the tree itself, must find
a ground for one record of every series a reader rebuilds (the reviewer, 2026-12-09: release-9's ground.py read
tools-v1.4's proof of the stress records alone as speaking for every record, and the gate's repeat step, which
reads the test_ground line of the tools tag's message, did not see it).

  ground_sample.py TREE      one line per sampled record, as ground.py check prints it; exit 1 if any is "none"
                             or a directory under records/ is neither a rebuilt series nor on NOT_REBUILT, or a
                             kind the site shows (site/kinds.json) has no record in the sample

A series is records/<dir>, or, for the records that lie under their configuration (libs/<lib>/<kind>/<unit>/configs/
<id>/records/<name>-<date>/), the kind's <name>, whatever the library and the date. Its records are those of the libraries' ledgers (records/ledger/libs/<lib>/<kind>/
<unit>.tsv, the last line of a record) and those the tree's tools' proof file (lab/tools/model/proofs/<tag>.tsv,
the tag RELEASE names) lists, or, for a series it does not list, the proof its carried file names
(proofs/<tag>-carried.tsv, tools-v1.4.2 on). The sample is, per series, the first record by path whose last ledger line, or else
whose proof line, is MATCH and which is in the tree. A series with records but none MATCH fails. The last lines say how
many records of each kind were looked at."""
import glob, json, os, re, subprocess, sys

# directories under records/ allowed to have no candidate (a ledger or proof line), and why; a directory with a candidate
# is a series and is sampled, on this list or not (stress and stress-campaigns become series when a library's ledger
# or the tools' proof names their records)
NOT_REBUILT = {
    "bench": "benchmark version 1, archived (records/archived.json)",
    "size": "the size tables, read from builds, not records of a run",
    "campaign": "per-board summaries of the stress campaigns, made by reference.py from their records",
    "stress-campaigns": "the ISR stress campaigns' public part: in this tree no record of it has a ledger or proof line",
    "ledger": "the libraries' ledgers",
    "stress": "the stress records: in this tree no record of it has a ledger or proof line",
}


def tools_tag(tree):
    for l in open(os.path.join(tree, "RELEASE")):
        w = l.split()
        if len(w) >= 2 and w[0] == "tools":
            return w[1]
    sys.exit("RELEASE names no tools")


def read_proof(tree, tag):
    out = {}
    pf = os.path.join(tree, "lab", "tools", "model", "proofs", f"{tag}.tsv")
    if os.path.isfile(pf):
        for l in open(pf):
            w = l.rstrip("\n").split("\t")
            if len(w) >= 2 and not l.startswith("#"):
                out[w[0]] = w[1]
    return out


def proofs(tree, tag, seen=()):
    """record -> result of the proof of TAG, and for a series that proof does not list, of the proof a carried line
    names (proofs/<tag>-carried.tsv: series<TAB>the tag whose proof it carries<TAB>why; followed as lab/tools/ground.py
    does, an earlier carried file in turn; a circle stops the run)"""
    if tag in seen:
        sys.exit(f"carried proofs in a circle: {' -> '.join(seen + (tag,))}")
    out = read_proof(tree, tag)
    covered = {series_of(r) for r in out}
    cf = os.path.join(tree, "lab", "tools", "model", "proofs", f"{tag}-carried.tsv")
    if os.path.isfile(cf):
        for l in open(cf):
            w = l.rstrip("\n").split("\t")
            if len(w) < 2 or l.startswith("#"):
                continue
            s = "records/" + w[0]
            if s in covered:
                continue   # the newest proof that lists a series speaks for it
            for r, v in proofs(tree, w[1], seen + (tag,)).items():
                if series_of(r) == s:
                    out[r] = v
    return out


def series_of(path):
    p = path.split("/")
    if len(p) > 8 and (p[0], p[4], p[6]) == ("libs", "configs", "records"):
        return f"libs/*/{p[2]}/{re.sub(r'-20[0-9][0-9]-?[0-9][0-9]-?[0-9][0-9].*', '', p[7])}"
    return "/".join(p[:2]) if len(p) > 2 and p[0] == "records" else None


def main(tree):
    tree = os.path.abspath(tree)
    led, kind = {}, {}   # record -> its last result; record -> its kind, by the ledger that has it
    for f in sorted(glob.glob(os.path.join(tree, "records", "ledger", "libs", "*", "*", "*.tsv"))):
        for l in open(f):
            w = l.rstrip("\n").split("\t")
            if len(w) >= 6 and not l.startswith("#"):
                led[w[0]] = w[5]
                kind[w[0]] = f.split(os.sep)[-2]
    tag = tools_tag(tree)
    proof = proofs(tree, tag)
    cand = {}   # series -> sorted candidate records (MATCH, in the tree)
    seen = set()
    for src in (led, proof):
        for r, v in src.items():
            s = series_of(r)
            if s is None:
                continue
            seen.add(s)
            if v == "MATCH" and os.path.isfile(os.path.join(tree, r)):
                cand.setdefault(s, set()).add(r)
    bad = 0
    for s in sorted(seen - set(cand)):
        print(f"FAIL\t{s}\trecords in the ledgers or the proof of {tag}, none MATCH in the tree")
        bad += 1
    for d in sorted(os.listdir(os.path.join(tree, "records"))):
        s = f"records/{d}"
        if not os.path.isdir(os.path.join(tree, s)) or s in seen:
            continue
        if d in NOT_REBUILT:
            print(f"note\t{s}\tnot a rebuilt series: {NOT_REBUILT[d]}")
        else:
            print(f"FAIL\t{s}\tno record of it in the ledgers or the proof of {tag}, and not on NOT_REBUILT")
            bad += 1
    sample = [sorted(cand[s])[0] for s in sorted(cand)]
    if not sample:
        print("FAIL\tno series to sample")
        return 1
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(tree, "lab", "tools", "ground.py"), "check", "."]
                       + sample, cwd=tree, capture_output=True, text=True)
    out = r.stdout.splitlines()
    print("\n".join(out))
    if r.returncode or len(out) != len(sample):
        print(f"FAIL\tground.py check exit {r.returncode}, {len(out)} lines for {len(sample)} records: {r.stderr[-300:]}")
        return 1
    none = [series_of(l.split("\t")[1]) for l in out if not l.startswith("ground\t")]
    bad += len(none)
    n = {}
    for s in sample:
        n[kind.get(s)] = n.get(kind.get(s), 0) + 1
    for k in json.load(open(os.path.join(tree, "site", "kinds.json")))["kinds"]:   # every kind the site shows
        u = k["unit_kind"]
        print(f"{'kind' if n.get(u) else 'FAIL'}\t{u}\t{n.get(u, 0)} records looked at")
        bad += not n.get(u)
    print(f"{len(sample)} series sampled on {tag}; " +
          (f"no ground for: {', '.join(none)}" if none else "each has a ground"))
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
