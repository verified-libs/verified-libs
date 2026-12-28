#!/usr/bin/env python3
"""hostbuild.py [--large] OUT [ADAPTER...]: the cryptographic-primitives kind's host test, one build per configuration (inside the
toolchain image; make test calls it). A configuration's line in ../build.txt says what it is built from: a library's
configurations are often the same sources with other defines (Mbed TLS's SHA256_SMALLER, wolfCrypt's variants), whose
symbols would collide in one binary, so each configuration is its own test binary: test_crypto.c, kat.c and our
reference, the configuration's adapter (compiled with -DVL_ADAPTER=<adapter> -DVL_NAME="<its name>" and the line's
defs) and its library's sources (with the same defs), or its Rust crate's static library.

Variants: "x86_64" (-O2), "x86_64-sanitizers" (address and undefined behaviour), "i386" (-m32: a 32-bit size_t, as on
the boards; not for a Rust configuration, the image has no i686 Rust target). A configuration whose build.txt line has
host=no (code that runs on the boards only, as Thumb-2 assembly) is not built here: its known answers are the boards'.

Not defined by the C standard (the same rule for every library): what the checks of NOT_DEFINED
report is recorded and does not decide, when every answer is right in every build; every other report of either sanitizer
stops the test, as before. So the sanitizers' build leaves these checks out, and one more build of each configuration, "reports",
has them alone and goes on after a report: "not_defined_by_c" [{check, file, line, words}], each place once, empty where
there is none.

build.txt, one configuration per line, tab-separated: the adapter, then key=value fields (values space-separated):
  lang=c|rust      src=<files under LIBS>   inc=<dirs under LIBS>   kinc=<dirs under kinds/crypto, before inc: a
                   library's own headers on its branch, as wolfCrypt's user_settings.h>   defs=<-D...>
                   adapter=<file under kinds/crypto>   hostdefs=<-D... of the host builds only>
  prim=<primitive>   chacha20-poly1305, aes-gcm, aes-ccm (an aead_adapter, ../aead_kind.h: test_aead.c and kat_aead.c instead of
                   test_crypto.c and kat.c); without it SHA-256
  host_more=<-D...>   one more host build, "x86_64-more" (-O2, with these defines too), where the library picks other code
                   by the core and a define chooses the boards' form; host_more_is=<what it is, in words, for the record>
  no_stream=, no_in_place=, no_lengths=<why this build has no streamed form, is not run in place, or does not take some
                   key, nonce or tag lengths, where that is this build's and not the library's>
  no_long=, no_long_aad=, no_long_open=<why the long messages, the long additional data or the opening of a long message
                   are not all taken: the library's own words and their place>
  crate=<dir under kinds/crypto> cfg=<rustc --cfg values, boards> hostcfg=<--cfg values, host>   host=no
  measured=no      a configuration the pages name and nobody measures here: not built, no slots, no unit.tsv entry
  (a cfg or hostcfg value "+name" is a Cargo feature of the glue crate, given with --features)
--large: test_large.c instead (the large lengths, x86_64 only, build/gen/large.h; make large), into
OUT/host-large.json, its builds and logs in OUT/large/ (the known-answer runs' logs stay). Writes
OUT/<variant>/<adapter>/{test,log.txt,run.txt} and OUT/host-kat.json: {adapter: {variant: {sets: [{adapter, name,
vectors, passed}], reference, exit}, "pass": bool}}; an AEAD configuration's variants also have not_taken [{name, vectors,
why}] and refused_output (what a refused tag leaves in the output); "pass": every variant built, ended with 0 and passed every vector of
at least one set. Prints each run's last line and the count of runs. Exit 1 when a configuration fails a set or a sanitizer stops it."""
import json
import os
import re
import shlex
import subprocess
import sys

HARNESS = {None: ("ref_sha256.c", "kat.c", "test_crypto.c"),
           "chacha20-poly1305": ("ref_sha256.c", "kat_aead.c", "test_aead.c")}   # by build.txt's prim
HARNESS["aes-gcm"] = HARNESS["aes-ccm"] = HARNESS["chacha20-poly1305"]
NIST = {"aes-gcm": "kat_aead_nist.bin", "aes-ccm": "kat_aead_nist_ccm.bin"}       # gen-aead.py --nist
HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
LIBS = os.environ.get("LIBS", "/libs")
# the undefined-behaviour checks whose reports are recorded and do not decide, and why; an entry is the reviewer's to add
NOT_DEFINED = {"shift-base": "GCC does not use the latitude the C standard gives it here and documents the result (its manual, "
                             "\"Integers implementation\")"}
VARIANTS = {"x86_64": ["-O2", "-g"],
            "x86_64-sanitizers": ["-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined",
                                  "-fno-sanitize-recover=all"] + [f"-fno-sanitize={c}" for c in NOT_DEFINED],
            "i386": ["-m32", "-O2", "-g"]}


def read_build():
    out = {}
    for n, ln in enumerate(open(os.path.join(KIND, "build.txt")), 1):
        ln = ln.split("#")[0].rstrip("\n")
        if not ln.strip():
            continue
        f = ln.split("\t")
        d = {"line": n}
        for kv in f[1:]:
            if kv.strip():
                k, _, v = kv.partition("=")
                d[k.strip()] = v.strip()
        if d.get("lang") not in ("c", "rust"):
            sys.exit(f"build.txt:{n}: lang=c or lang=rust")
        if d.get("prim") not in HARNESS:
            sys.exit(f"build.txt:{n}: prim={d['prim']}: no host test for it")
        out[f[0].strip()] = d
    return out


def read_names():
    names = {}
    for ln in open(os.path.join(KIND, "configs.txt")):
        f = ln.split("#")[0].split(None, 2)
        if len(f) == 3:
            names[f[0]] = f[2].strip()
    return names


def sh(cmd, log, cwd=None, env=None):
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    log.write("$ " + " ".join(shlex.quote(c) for c in cmd) + "\n" + r.stdout + r.stderr)
    return r.returncode


def rust_lib(ad, d, variant, out, log):
    """the configuration's crate as a static library for the host (x86_64), with its host cfg; LIBS/crates is the
    vendored registry (fetch.sh)"""
    crate = os.path.join(KIND, d["crate"])
    tdir = os.path.join(out, "rust", ad)
    home = os.path.join(out, "cargo-home")
    os.makedirs(home, exist_ok=True)
    open(os.path.join(home, "config.toml"), "w").write(
        f'[source.crates-io]\nreplace-with = "vl"\n[source.vl]\ndirectory = "{LIBS}/crates"\n[net]\noffline = true\n')
    toks = d.get("hostcfg", "").split()   # "+name": a Cargo feature of the glue crate; else a rustc --cfg value
    flags = " ".join(f"--cfg {c}" for c in toks if not c.startswith("+"))
    feats = [c[1:] for c in toks if c.startswith("+")]
    if variant == "x86_64-sanitizers":
        flags += " -C debuginfo=1"
    env = dict(os.environ, CARGO_HOME=home, RUSTFLAGS=flags.strip())
    if sh(["cargo", "build", "-q", "--offline", "--locked", "--release", "--manifest-path",
           os.path.join(crate, "Cargo.toml"), "--target-dir", tdir] + (["--features", ",".join(feats)] if feats else []),
          log, env=env) != 0:
        return None
    libs = [os.path.join(tdir, "release", f) for f in os.listdir(os.path.join(tdir, "release")) if f.endswith(".a")]
    return libs[0] if len(libs) == 1 else None


def why_not(d, name, words):
    """why a set or a case is not taken: the test's words, or the build line's own (no_stream, no_in_place, no_lengths, no_long...)"""
    own = {"streamed": "no_stream", "in place": "no_in_place"}.get(name) or ("no_lengths" if words.startswith("a key, nonce or tag length") else
          {"long additional data": "no_long_aad", "long messages, opened": "no_long_open"}.get(name, "no_long") if words.startswith("longer than the library") else "")
    return d.get(own) or words


def build_one(ad, d, name, variant, out, harness):
    o = os.path.join(out, variant, ad)
    os.makedirs(o, exist_ok=True)
    log = open(os.path.join(o, "log.txt"), "w")
    flags = VARIANTS["x86_64" if variant == "x86_64-more" else variant]
    inc = ["-I", KIND, "-I", os.path.join(KIND, "build", "gen")] + sum((["-I", os.path.join(KIND, i)]
                                                                       for i in d.get("kinc", "").split()), []) \
        + sum((["-I", os.path.join(LIBS, i)] for i in d.get("inc", "").split()), [])
    defs = d.get("defs", "").split() + d.get("hostdefs", "").split() + (d["host_more"].split() if variant == "x86_64-more" else [])
    objs = []
    for src in harness:
        obj = os.path.join(o, src[:-2] + ".o")
        if sh(["gcc", "-std=c11", "-Wall", "-Wextra"] + flags + inc + [f"-DVL_TEST_ADAPTER={ad}", "-c",
                                                                       os.path.join(KIND, src), "-o", obj], log):
            return None, "build"
        objs.append(obj)
    obj = os.path.join(o, "adapter.o")
    cc = ["gcc", "-std=c11", "-Wall", "-Wextra"] + flags + inc + defs + [f"-DVL_ADAPTER={ad}", f'-DVL_NAME="{name}"']
    if sh(cc + ["-c", os.path.join(KIND, d["adapter"]), "-o", obj], log):
        return None, "build"
    objs.append(obj)
    for i, src in enumerate(d.get("src", "").split()):
        obj = os.path.join(o, f"lib{i}.o")
        if sh(["gcc", "-std=c11", "-w"] + flags + inc + defs + ["-c", os.path.join(LIBS, src), "-o", obj], log):
            return None, "build"
        objs.append(obj)
    if d["lang"] == "rust":
        a = rust_lib(ad, d, variant, out, log)
        if a is None:
            return None, "build"
        objs.append(a)
    exe = os.path.join(o, "test")
    if sh(["gcc"] + flags + objs + ["-o", exe, "-lm", "-lpthread", "-ldl"], log):
        return None, "build"
    return exe, None


def reports(stderr, check):
    """the places a sanitizer named, each once: [{check, file (under LIBS or kinds/crypto), line, words}]"""
    out = {}
    for m in re.finditer(r"^(\S+?):(\d+):\d+: runtime error: (.*)$", stderr, re.M):
        f = m.group(1)
        for root in (LIBS, KIND):
            f = os.path.relpath(f, root) if f.startswith(root + "/") else f
        out.setdefault((f, int(m.group(2))), {"check": check, "file": f, "line": int(m.group(2)), "words": m.group(3)})
    return [out[k] for k in sorted(out)]


def main(a):
    big = a[:1] == ["--large"]
    a = a[1:] if big else a
    if not a:
        sys.exit(__doc__)
    out, only = os.path.abspath(a[0]), set(a[1:])
    variants = ["x86_64"] if big else list(VARIANTS)
    work = os.path.join(out, "large") if big else out
    cfgs, names = read_build(), read_names()
    res, bad, runs = {}, 0, 0
    for ad, d in cfgs.items():
        if (only and ad not in only) or d.get("measured") == "no":
            continue
        if d.get("host") == "no":
            res[ad] = {"host": "no"}
            print(f"{ad}: not on the host (build.txt host=no): the boards' known answers only")
            continue
        if big and d.get("prim"):     # the large lengths are SHA-256's
            continue
        harness = ("test_large.c",) if big else HARNESS[d.get("prim")]
        args = [os.path.join(KIND, "build", "gen", NIST[d["prim"]])] if d.get("prim") in NIST else []
        r = {}
        for variant in variants + (["x86_64-more"] if d.get("host_more") and not big else []):
            if variant == "i386" and d["lang"] == "rust":
                continue
            exe, err = build_one(ad, d, names.get(ad, ad), variant, work, harness)
            if exe is None:
                print(f"{ad} {variant}: the {err} failed ({work}/{variant}/{ad}/log.txt)")
                r[variant] = {"error": err}
                bad += 1
                continue
            runs += 1
            p = subprocess.run([exe] + args, capture_output=True, text=True, env=dict(os.environ, ASAN_OPTIONS="detect_leaks=0"))
            open(os.path.join(work, variant, ad, "run.txt"), "w").write(p.stdout + p.stderr)
            sets = [dict(zip(("adapter", "name", "vectors", "passed"), ln.split("\t")[1:]))
                    for ln in p.stdout.splitlines() if ln.startswith("KAT\t")]
            sets = [{"adapter": s["adapter"], "name": s["name"], "vectors": int(s["vectors"]),
                     "passed": int(s["passed"])} for s in sets]
            r[variant] = {"sets": [s for s in sets if s["adapter"] != "reference"],
                          "reference": [s for s in sets if s["adapter"] == "reference"], "exit": p.returncode}
            if d.get("prim"):
                r[variant]["not_taken"] = [dict(zip(("name", "vectors", "why"), (f[2], int(f[3]), why_not(d, f[2], f[4]))))
                                           for f in (ln.split("\t") for ln in p.stdout.splitlines()) if f[0] == "NOT"]
                r[variant]["later"] = {f[2]: int(f[3]) for f in (ln.split("\t") for ln in p.stdout.splitlines()) if f[0] == "LATER"}
                r[variant]["refused_output"] = [w for ln in p.stdout.splitlines() if ln.startswith("REFUSED\t")
                                                for w in ln.split("\t")[2].split()]
            last = (p.stdout.strip().splitlines() or ["(no output)"])[-1]
            print(f"{ad} {variant}: exit {p.returncode}: {last}")
            if p.returncode != 0:
                bad += 1
                tail = (p.stdout + p.stderr).strip().splitlines()[-12:]
                print("\n".join("    " + t for t in tail))
        r["pass"] = all(v.get("exit") == 0 and bool(v.get("sets")) and all(s["vectors"] > 0 and s["passed"] == s["vectors"]
                                                                            for s in v["sets"]) for v in r.values())
        if r["pass"] and not big:
            r["not_defined_by_c"] = []
            for check in NOT_DEFINED:
                VARIANTS["reports"] = ["-O1", "-g", f"-fsanitize={check}"]
                exe, err = build_one(ad, d, names.get(ad, ad), "reports", work, harness)
                p = subprocess.run([exe] + args, capture_output=True, text=True) if exe else None
                if p is None or p.returncode != 0:
                    print(f"{ad} reports: {'the ' + err + ' failed' if p is None else 'exit %d' % p.returncode}")
                    r["pass"], bad = False, bad + 1
                    break
                found = reports(p.stderr, check)
                r["not_defined_by_c"] += found
                for x in found:
                    print(f"{ad} reports: {x['file']}:{x['line']}: not defined by the C standard ({check}), the answers right in every build")
            VARIANTS.pop("reports", None)
        if not r["pass"] and not bad:
            bad += 1
        res[ad] = r
    json.dump(res, open(os.path.join(out, "host-large.json" if big else "host-kat.json"), "w"), indent=1)
    ran = [a for a, r in res.items() if "pass" in r]
    print(f"hostbuild{' --large' if big else ''}: {len(ran)} configurations, {runs} runs, "
          f"{sum(1 for a in ran if not res[a]['pass'])} configurations not passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
