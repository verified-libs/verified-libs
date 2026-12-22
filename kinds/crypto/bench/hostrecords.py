#!/usr/bin/env python3
"""hostrecords.py OUT HOSTDIR: the cryptographic-primitives kind's host known-answer records (update.tsv shared_build,
after the boards): from HOSTDIR/host-kat.json and host-large.json (bench/hostkat.sh in update.sh's host stage), one
record per configuration of KB_ADAPTERS, OUT/host/<adapter>.json (crypto-host/1), which kinds.py
places as configs/<id>/records/crypto-host-<date>/host.json (update.tsv sizes_record):
  {schema, adapter, time, bench_commit, toolchain_image, host_builds: [the builds that ran],
   sets: [{name, source, vectors, passed}], pass, board_sets_on_host, rows: {adapter: {}}}
"sets" are the host's own sets; the boards' five sets run again on the host (kat.c, the same cases the boards run) are
a cross-check kept apart, "board_sets_on_host": {vectors, passed, builds}, so that no case is counted twice.
A set's "source" names its file or "generated (ours)" and the builds it ran in; "vectors" is the set's count in one
build, "passed" the fewest any build passed. A configuration that runs on the boards only (build.txt host=no) has no
host record. Nothing is run here."""
import json
import os
import sys
import time

SOURCE = {"CAVP SHA256ShortMsg": "SHA256ShortMsg.rsp (NIST CAVP)", "CAVP SHA256LongMsg": "SHA256LongMsg.rsp (NIST CAVP)",
          "CAVP SHA256Monte": "SHA256Monte.rsp (NIST CAVP), 100 checkpoints", "generated lengths": "generated (ours)",
          "streaming splits": "generated (ours)", "edge cases": "generated (ours)",
          "board sets": "the boards' five sets, run on the host (kat.c)", "large lengths": "generated (ours), 2^29 bytes to 5 GiB"}
BUILDS = {"x86_64": "x86_64", "x86_64-sanitizers": "x86_64 with the address and undefined-behaviour sanitizers",
          "i386": "i386"}
# a Rust configuration's sanitizer build: the harness and the adapter are instrumented, the crate is not (hostbuild.py
# rust_lib(): the toolchain's stable rustc builds it), so the record does not claim it
RUST_SANITIZERS = ("x86_64 with the address and undefined-behaviour sanitizers on the test code and adapter, not on the "
                   "library's own code")


def rust_configs():
    """the configurations of ../build.txt with lang=rust"""
    out = set()
    for ln in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build.txt")):
        f = [x.strip() for x in ln.split("#")[0].rstrip("\n").split("\t")]
        if f[0] and "lang=rust" in f[1:]:
            out.add(f[0])
    return out


def main(out, hostdir):
    kat = json.load(open(os.path.join(hostdir, "host-kat.json")))
    big = json.load(open(os.path.join(hostdir, "host-large.json")))
    ads = [a for a in os.environ.get("KB_ADAPTERS", "").split(",") if a] or sorted(kat)
    commits = dict(l.split()[:2] for l in open(os.environ["COMMITS"]) if l.strip()) if os.environ.get("COMMITS") else {}
    n, rust = 0, rust_configs()
    for ad in ads:
        names = dict(BUILDS, **({"x86_64-sanitizers": RUST_SANITIZERS} if ad in rust else {}))
        r = kat.get(ad)
        if r is None or r.get("host") == "no":
            print(f"{ad}: no host record (its known answers are the boards')")
            continue
        runs = {b: v for b, v in r.items() if isinstance(v, dict) and "sets" in v}
        if r.get("pass") is not True or not runs:   # a missing verdict is no pass
            sys.exit(f"{ad}: the host test did not pass in every build, or says no verdict ({sorted(runs)}): no record")
        if (big.get(ad) or {}).get("pass") is not True:
            sys.exit(f"{ad}: the large lengths did not pass, or were not run (make large): no record")
        sets = {}
        for b, v in runs.items():
            for x in v["sets"]:
                s = sets.setdefault(x["name"], {"builds": [], "vectors": x["vectors"], "passed": x["passed"]})
                s["builds"].append(names[b])
                s["passed"] = min(s["passed"], x["passed"])
        for x in big[ad]["x86_64"]["sets"]:
            sets[x["name"]] = {"builds": [BUILDS["x86_64"]], "vectors": x["vectors"], "passed": x["passed"]}
        board = sets.pop("board sets", None)
        if board is None or set(sets) != set(SOURCE) - {"board sets"}:
            sys.exit(f"{ad}: the host's sets are {sorted(sets)}, not the kind's: no record")
        rows = [{"name": k, "source": f"{SOURCE.get(k, k)}; {', '.join(v['builds'])}", "vectors": v["vectors"],
                 "passed": v["passed"]} for k, v in sets.items()]
        rec = {"schema": "crypto-host/1", "adapter": ad, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "bench_commit": commits.get("tools", ""), "toolchain_image": "localhost/verified-libs/toolchain:2026-12-02",
               "host_builds": [names[b] for b in runs], "sets": rows,
               "pass": all(x["passed"] == x["vectors"] for x in rows)
               and board["passed"] == board["vectors"],
               "board_sets_on_host": {"vectors": board["vectors"], "passed": board["passed"],
                                                 "builds": board["builds"]}, "rows": {ad: {}}}
        p = os.path.join(out, "host", f"{ad}.json")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as fh:
            json.dump(rec, fh, indent=1)
            fh.write("\n")
        n += 1
    print(f"hostrecords: {n} host records")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
