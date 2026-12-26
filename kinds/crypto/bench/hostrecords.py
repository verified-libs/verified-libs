#!/usr/bin/env python3
"""hostrecords.py OUT HOSTDIR: the cryptographic-primitives kind's host known-answer records (update.tsv shared_build,
after the boards): from HOSTDIR/host-kat.json and host-large.json (bench/hostkat.sh in update.sh's host stage), one
record per configuration of KB_ADAPTERS, OUT/host/<adapter>.json (crypto-host/1), which kinds.py
places as configs/<id>/records/crypto-host-<date>/host.json (update.tsv sizes_record):
  {schema, adapter, time, bench_commit, toolchain_image, host_builds: [the builds that ran],
   sets: [{name, source, vectors, passed}], pass, board_sets_on_host, rows: {adapter: {}}}
"sets" are the host's own sets; the boards' five sets run again on the host (kat.c, the same cases the boards run) are
a cross-check kept apart, "board_sets_on_host": {vectors, passed, builds}, so that no case is counted twice.
An AEAD configuration's record (build.txt prim=) has its primitive, its own sets (AEAD_SOURCE), and besides: "not_taken"
[{name, vectors, why}], the cases outside what the library takes, "refused_output", what a refused tag leaves in the output,
and "host_other_code" where build.txt says the host runs other code of the library than the boards (host_other=) or the
host builds have defines of their own ("host_options", hostdefs= and hostcfg=). It has no large lengths.
"not_defined_by_c" [{check, file, line, words}]: places in the library's code that the C standard does not define, as
hostbuild.py found them, every answer right in every build; for SHA-256's only where there is one.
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
W = "chacha20_poly1305_test.json (Wycheproof)"
AEAD_SOURCE = {"Wycheproof, valid": W, "Wycheproof, changed tags": W, "RFC 8439 examples": "RFC 8439, sections 2.8.2 and A.5",
               "block counter": "chacha20_counter_test.json (Wycheproof)", "board sets": "the boards' five sets, run on the host (kat_aead.c)",
               **{k: "generated (ours), answers from OpenSSL" for k in ("generated lengths", "in place", "in place, opened", "in place, host only", "streamed", "streamed, sealed", "shorter tags", "an operation given up")},
               **{k: "generated (ours)" for k in ("refusals", "input shorter than the tag", "pointer offsets and repeated calls")}}
G, N = "aes_gcm_test.json (Wycheproof)", "gcmtestvectors.zip (NIST CAVP)"
GCM_SOURCE = dict(AEAD_SOURCE, **{"Wycheproof, valid": G, "Wycheproof, changed tags": G, "NIST CAVP, encrypt": N, "NIST CAVP, decrypt": N,
                                  "counter wrap, ours": "generated (ours, bench/gcm_wrap_vectors.py), answers of our own second implementation and OpenSSL's",
                                  "long messages": "generated (ours), answers from OpenSSL"})
C = "aes_ccm_test.json (Wycheproof)"
CCM_SOURCE = dict(AEAD_SOURCE, **{"Wycheproof, valid": C, "Wycheproof, changed tags": C, **{f"NIST CAVP, {w}": "ccmtestvectors.zip (NIST CAVP)" for w in ("encrypt", "decrypt")},
                                  **{k: "generated (ours), answers from OpenSSL" for k in ("nonce and tag lengths", "long messages", "long additional data")},
                                  "too long for the nonce": "generated (ours)"})
for k in ("RFC 8439 examples", "block counter"):
    del GCM_SOURCE[k], CCM_SOURCE[k]
SOURCES = {None: SOURCE, "aes-gcm": GCM_SOURCE, "aes-ccm": CCM_SOURCE}
# a set the test has had since tools-v1.21.43: a record made before it stays as it is (cryptohostverify.sh)
LATER = {"an operation given up"}
AEAD_ALWAYS = {"Wycheproof, valid", "Wycheproof, changed tags", "generated lengths", "refusals", "pointer offsets and repeated calls", "board sets"}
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


def build_lines():
    """{adapter: its build.txt fields}"""
    out = {}
    for ln in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build.txt")):
        f = [x.strip() for x in ln.split("#")[0].rstrip("\n").split("\t")]
        if f[0]:
            out[f[0]] = dict(x.partition("=")[::2] for x in f[1:] if x)
    return out


def main(out, hostdir):
    kat = json.load(open(os.path.join(hostdir, "host-kat.json")))
    big = json.load(open(os.path.join(hostdir, "host-large.json")))
    ads = [a for a in os.environ.get("KB_ADAPTERS", "").split(",") if a] or sorted(kat)
    commits = dict(l.split()[:2] for l in open(os.environ["COMMITS"]) if l.strip()) if os.environ.get("COMMITS") else {}
    n, rust, lines = 0, rust_configs(), build_lines()
    for ad in ads:
        names = dict(BUILDS, **({"x86_64-sanitizers": RUST_SANITIZERS} if ad in rust else {}))
        if lines.get(ad, {}).get("host_more"):
            names["x86_64-more"] = f"x86_64 with {lines[ad]['host_more'].replace('-D', '')} ({lines[ad]['host_more_is']})"
        r = kat.get(ad)
        if r is None or r.get("host") == "no":
            print(f"{ad}: no host record (its known answers are the boards')")
            continue
        runs = {b: v for b, v in r.items() if isinstance(v, dict) and "sets" in v}
        if r.get("pass") is not True or not runs:   # a missing verdict is no pass
            sys.exit(f"{ad}: the host test did not pass in every build, or says no verdict ({sorted(runs)}): no record")
        prim = lines.get(ad, {}).get("prim")
        if not prim and (big.get(ad) or {}).get("pass") is not True:
            sys.exit(f"{ad}: the large lengths did not pass, or were not run (make large): no record")
        sets = {}
        for b, v in runs.items():
            for x in v["sets"]:
                s = sets.setdefault(x["name"], {"builds": [], "vectors": x["vectors"], "passed": x["passed"]})
                s["builds"].append(names[b])
                s["passed"] = min(s["passed"], x["passed"])
        for x in big[ad]["x86_64"]["sets"] if not prim else ():
            sets[x["name"]] = {"builds": [BUILDS["x86_64"]], "vectors": x["vectors"], "passed": x["passed"]}
        board = sets.pop("board sets", None)
        source = SOURCES.get(prim, AEAD_SOURCE)
        always = AEAD_ALWAYS | ({"NIST CAVP, encrypt", "NIST CAVP, decrypt"} if prim in ("aes-gcm", "aes-ccm") else {"RFC 8439 examples"})
        if all(any(n["name"] == "Wycheproof, changed tags" for n in v.get("not_taken", [])) for v in runs.values()):
            always = always - {"Wycheproof, changed tags"}      # AES-CCM's have 12-byte nonces: a library may not take them
        if board is None or (not always <= set(sets) | {"board sets"} or not set(sets) <= set(source) if prim
                             else set(sets) != set(SOURCE) - {"board sets"}):
            sys.exit(f"{ad}: the host's sets are {sorted(sets)}, not the kind's: no record")
        rows = [{"name": k, "source": f"{source.get(k, k)}; {', '.join(v['builds'])}", "vectors": v["vectors"],
                 "passed": v["passed"]} for k, v in sets.items()]
        rec = {"schema": "crypto-host/1", "adapter": ad, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "bench_commit": commits.get("tools", ""), "toolchain_image": "localhost/verified-libs/toolchain:2026-12-02",
               "host_builds": [names[b] for b in runs], "sets": rows,
               "pass": all(x["passed"] == x["vectors"] for x in rows)
               and board["passed"] == board["vectors"],
               "board_sets_on_host": {"vectors": board["vectors"], "passed": board["passed"],
                                                 "builds": board["builds"]}, "rows": {ad: {}}}
        if prim or r.get("not_defined_by_c"):
            rec["not_defined_by_c"] = r["not_defined_by_c"]
        if prim:
            some = next(iter(runs.values()))
            if any(v["not_taken"] != some["not_taken"] or v["refused_output"] != some["refused_output"] for v in runs.values()):
                sys.exit(f"{ad}: the builds differ in what the library takes or leaves after a refused tag: no record")
            rec.update(primitive=prim, not_taken=some["not_taken"], refused_output=some["refused_output"])
            opts = lines[ad].get("hostdefs", "").split() + [f"--cfg {x}" for x in lines[ad].get("hostcfg", "").split()]
            rec.update({k: v for k, v in (("host_options", opts), ("host_other_code", lines[ad].get("host_other"))) if v})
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
