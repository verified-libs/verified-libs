#!/usr/bin/env python3
"""carried.py REPO TAG REF CARRIED HOSTSIDE INPUTS: the check of a tools version's carried proofs (LAYOUT.md; tools-v1.4.2,
the reviewer, 2026-12-09), run by tag.sh. For each line of CARRIED (proofs/TAG-carried.tsv: series, FROM, why):
  - FROM is a tag of REPO, and its proof (proofs/FROM.tsv at FROM, or a line of FROM's own carried file) has the series;
  - every path that changed between FROM and REF under the series' build inputs (INPUTS, build-inputs.tsv) is a test
    (test_*, test-*), its test data (*/test-data/*), a copy's stored difference (*/xcore-diffs/*) or a text (*.md,
    README*), or has a row in HOSTSIDE (proofs/TAG-host-side.tsv: reviewed, no number moves).
No CARRIED file: nothing to check (exit 0). Exit 0: every line holds; 1: a line does not (each reason printed); 2: the
arguments or files are not of that form."""
import fnmatch, os, subprocess, sys

EXEMPT = ["*/test_*", "test_*", "*/test-*", "*/test-data/*", "*/xcore-diffs/*", "*.md", "*/README*", "README*"]


def git(repo, *a):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    return r.returncode, r.stdout


def rows(p):
    return [l.rstrip("\n").split("\t") for l in open(p) if l.strip() and not l.startswith("#")]


def main(a):
    if len(a) != 7:
        print(__doc__.split("\n")[0], file=sys.stderr); return 2
    repo, tag, ref, carried, hostside, inputs = a[1:]
    if not os.path.isfile(carried):
        print("carried: no carried proofs"); return 0
    inp = {r[0]: r[1].split() for r in rows(inputs) if len(r) >= 2}
    reviewed = {r[0] for r in rows(hostside) if r} if os.path.isfile(hostside) else set()
    bad, n = [], 0
    for r in rows(carried):
        if len(r) < 3 or not r[2].strip():
            print(f"carried: line {r!r} is not series, tag, why", file=sys.stderr); return 2
        series, frm = r[0], r[1]
        n += 1
        if series not in inp:
            bad.append(f"{series}: no build inputs in {os.path.basename(inputs)}"); continue
        if git(repo, "rev-parse", "-q", "--verify", f"refs/tags/{frm}")[0]:
            bad.append(f"{series}: {frm} is not a tag"); continue
        rc, proof = git(repo, "show", f"{frm}:lab/tools/model/proofs/{frm}.tsv")
        has = rc == 0 and any(l.startswith(f"records/{series}/") for l in proof.split("\n"))
        if not has:
            rc, c = git(repo, "show", f"{frm}:lab/tools/model/proofs/{frm}-carried.tsv")
            has = rc == 0 and any(l.split("\t")[0] == series for l in c.split("\n") if not l.startswith("#"))
        if not has:
            bad.append(f"{series}: {frm} has no proof of the series (nor carries one)"); continue
        rc, out = git(repo, "diff", "--name-only", frm, ref, "--", *inp[series])
        if rc:
            bad.append(f"{series}: git diff {frm} {ref} failed"); continue
        for p in out.split():
            if any(fnmatch.fnmatch(p, e) for e in EXEMPT) or p in reviewed:
                continue
            bad.append(f"{series}: {p} changed since {frm}, a build input without a reviewed host-side row")
    for b in bad:
        print(f"carried: {b}")
    print(f"carried: {n} line(s), {'every one holds' if not bad else f'{len(bad)} reason(s) not to carry'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
