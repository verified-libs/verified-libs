"""The host run of the board harness (pbmain.c with host_board.h): for each configuration, the same harness file, our
reference, the null codec, bsum.c and the board's vectors.c, linked with the configuration's objects as onepb.py's
recipes() names them (the same sources, generated code and flags but the host compiler, with AddressSanitizer and
UBSan), run once as the series and once as the smoke; their result blocks decoded (pbdecode.py). The four sets' bits are then set beside step A's host results
(host/cases.py --json) case by case: the board's verdicts must be step A's. Every library; not the controls.

Runs in the toolchain image (verified-libs/toolchain:2026-11-29), offline, after bench/pbbuild.sh has made build/gen:
  python3 -I bench/hostrun.py OUT_DIR STEPA_DIR
STEPA_DIR holds step A's res_<library>.json. Writes OUT_DIR/<adapter>.words, .json and compare.txt, and
OUT_DIR/expected-sets.json (committed as bench/expected-sets.json): each case's message, and per configuration the
bits step A's verdicts give, which the board's runs are judged by (bench/pbrecords.py); a held configuration's (in
../held/configs.txt) go to OUT_DIR/held-expected-sets.json instead (committed as held/expected-sets.json). Exit 0 if
every configuration's every case agrees.

The mapping (pbmain.c sets(), host/cases.py): valid_dec is set where step A's "decode" is not "same"; valid_enc where
its "encode" is not "same"; accept where its "result" is not "same"; malformed and capacity where it is "accepted". A
message the library does not claim is "not claimed" there and has no bit here. Step A's round trip (the library
decoding its own bytes) is a host check only.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import onepb      # noqa: E402  (recipes(), RUST_SUPPORTED, KIND, GEN)
import pbdecode   # noqa: E402

KIND, GEN = onepb.KIND, onepb.GEN
OUT, STEPA = sys.argv[1], sys.argv[2]
SAN = ["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=undefined"]
RES = {}   # a configuration whose step A result file is not res_<library>.json: ../held/hostrun.json adds its own
if os.path.exists(os.path.join(KIND, "held", "hostrun.json")):
    RES.update(json.load(open(os.path.join(KIND, "held", "hostrun.json"))))


def sh(cmd, cwd=KIND, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, env=env)
    if r.returncode:
        sys.exit(" ".join(cmd)[:600] + "\n" + r.stdout[-2000:] + r.stderr[-4000:])
    return r.stdout


def cc(lang, src, obj, extra):
    if lang == "c":
        return ["gcc", "-std=c11"] + SAN + [f"-I{KIND}", f"-I{HERE}"] + extra + ["-c", src, "-o", obj]
    return ["g++", f"-std={lang}", "-fno-exceptions", "-fno-rtti"] + SAN + [f"-I{KIND}", f"-I{HERE}"] + extra + \
        ["-c", src, "-o", obj]


def expected(res, n):
    """Step A's verdicts as the board's bits (the case indices set), per set."""
    def where(cases, bad):
        return [i for i, e in enumerate(cases) if bad(e)]
    out = {
        "valid_dec": where(res["valid"], lambda e: e["result"] != "not claimed" and e.get("decode") != "same"),
        "valid_enc": where(res["valid"], lambda e: e["result"] != "not claimed" and e.get("encode") != "same"),
        "accept": where(res["accept"], lambda e: e["result"] not in ("same", "not claimed")),
        "malformed": where(res["malformed"], lambda e: e["result"] == "accepted"),
        "capacity": where(res["capacity"], lambda e: e["result"] == "accepted"),
    }
    for k, cases in (("valid_dec", "valid"), ("accept", "accept"), ("malformed", "malformed"), ("capacity", "capacity")):
        if len(res[cases]) != n[k]:
            sys.exit(f"step A has {len(res[cases])} {cases} cases, the board's vectors {n[k]}")
    return out


def config_pins(kind_dir):
    """{configuration: {"libs": {library: commit}, "cargo_lock": sha256 or None}} at this tree: each configuration's
    libraries' pins (configs.txt's third column; libs.lock, held/libs.lock) and, for a Rust one, its workspace's
    Cargo.lock (rust/, held/rust/); the controls have none. lab/tools/preflight.py (check 4b) computes the same."""
    import hashlib
    locks = {}
    for f in ("libs.lock", "held/libs.lock"):
        p = os.path.join(kind_dir, f)
        if os.path.exists(p):
            for ln in open(p):
                fl = ln.split("#")[0].split()
                if len(fl) >= 3:
                    locks[fl[0]] = fl[2]
    out = {}
    for f, ws in (("configs.txt", "rust"), ("held/configs.txt", "held/rust")):
        p = os.path.join(kind_dir, f)
        if not os.path.exists(p):
            continue
        for ln in open(p):
            fl = ln.split("#")[0].split(None, 3)
            if len(fl) < 3 or fl[1] == "control":
                continue
            libs = {} if fl[2] == "-" else {x: locks.get(x) for x in fl[2].split(",")}
            cl = None
            if fl[1] == "rust":
                cp = os.path.join(kind_dir, ws, "Cargo.lock")
                if fl[0] == "pb_pbview" or not os.path.exists(cp):
                    cp = os.path.join(kind_dir, "rust", "Cargo.lock")
                cl = hashlib.sha256(open(cp, "rb").read()).hexdigest() if os.path.exists(cp) else None
            out[fl[0]] = {"libs": libs, "cargo_lock": cl}
    return out


def main():
    os.makedirs(f"{OUT}/obj", exist_ok=True)
    sh(["python3", "-I", f"{HERE}/vectors.py", os.path.join(GEN, "py"), f"{OUT}/vectors.c"])
    common = []
    for src, name in ((f"{KIND}/ref_codec.c", "ref_codec"), (f"{HERE}/null_codec.c", "null_codec"),
                      (f"{HERE}/bsum.c", "bsum"), (f"{OUT}/vectors.c", "vectors"),
                      (f"{HERE}/host_run_shim.c", "host_run_shim")):
        sh(cc("c", src, f"{OUT}/obj/{name}.o", []))
        common.append(f"{OUT}/obj/{name}.o")
    # the seven libraries; the controls are built to break (control 2 writes past its storage, which AddressSanitizer
    # stops here), and the board judges them by the read check and the guards
    rec = {a: r for a, r in onepb.recipes().items() if not a.startswith("pb_ctl")}
    crates = sorted({c for _, c in rec.values() if c})
    rust = {}
    if crates:
        cmd = ["cargo", "build", "-q", "-j4", "--offline", "--locked", "--release", "--target",
               "x86_64-unknown-linux-gnu", "--target-dir", f"{OUT}/rust"]
        ws = {}   # each crate from its own workspace (onepb.RUST_WS; a held crate's is held/rust), as onepb.py builds them
        for c in crates:
            ws.setdefault(onepb.RUST_WS[c[len("vl_"):]], []).append(c)
        for d, cs in sorted(ws.items()):
            sh(cmd + [x for c in cs for x in ("-p", c, "--features", f"{c}/host")], cwd=d,
               env=dict(os.environ, CARGO_HOME=f"{OUT}/cargo-home"))
        rust = {c: f"{OUT}/rust/x86_64-unknown-linux-gnu/release/lib{c}.a" for c in crates}
    bad, lines = 0, []
    exp = {"from": "step A's host results (host/cases.py --json), as the host run of the board harness gives them",
           "sets": None, "configs": {}}
    for a, (objs, crate) in sorted(rec.items()):
        mine = []
        for lang, src, name, extra in objs:
            o = f"{OUT}/obj/{a}-{name}.o"
            sh(cc(lang, src, o, extra))
            mine.append(o)
        for mode, nonce in (("smoke", "0x53"), ("series", "0")):   # the series last: d is its block below
            main_o = f"{OUT}/obj/{a}-main-{mode}.o"
            sh(cc("c", f"{HERE}/pbmain.c", main_o, ["-DVL_HOST_RUN", f"-DBENCH_CODEC={a}", f"-DVL_HOST_NONCE={nonce}"]))
            exe = f"{OUT}/{a}-{mode}"
            sh(["g++"] + SAN + [main_o] + common + mine + ([rust[crate]] if crate else []) + ["-lpthread", "-ldl", "-lm",
                                                                                              "-o", exe])
            words = sh([exe])
            open(f"{OUT}/{a}{'' if mode == 'series' else '-smoke'}.words", "w").write(words)
            d = pbdecode.decode([int(x, 16) for x in words.split()])
            if pbdecode.mode(d) != mode:
                sys.exit(f"{a}: the {mode} build ran {pbdecode.mode(d)}")
            if mode == "smoke":
                smoke = d
        json.dump(d, open(f"{OUT}/{a}.json", "w"), indent=1)
        c = d["configuration"]
        n = {"valid_dec": d["n_valid"], "accept": d["n_accept"], "malformed": d["n_malformed"],
             "capacity": d["n_capacity"]}
        res = json.load(open(os.path.join(STEPA, RES.get(a, f"res_{a[3:]}.json"))))
        want = expected(res, n)
        msgs = {k: [pbdecode.MSGS.index(e["msg"]) for e in res[k]] for k in ("valid", "accept", "malformed", "capacity")}
        if exp["sets"] is None:
            exp["sets"] = msgs
        elif exp["sets"] != msgs:
            sys.exit(f"{a}: step A's cases are not in the same order as the other libraries'")
        exp["configs"][a] = dict(want, readcheck=c["readcheck"])
        diffs = {k: (sorted(set(c[k]) - set(want[k])), sorted(set(want[k]) - set(c[k]))) for k in want
                 if set(c[k]) != set(want[k])}
        # the smoke's bits: step A's for the cases of M1 and M2, none for the others
        sm = smoke["configuration"]
        sdiffs = {k: sm[k] for k, s in (("valid_dec", "valid"), ("valid_enc", "valid"), ("accept", "accept"),
                                         ("malformed", "malformed"), ("capacity", "capacity"))
                  if sorted(sm[k]) != sorted(i for i in want[k] if msgs[s][i] in (0, 1))}
        if sdiffs:
            diffs["smoke"] = sdiffs
        ok = d["done"] == 1 and smoke["done"] == 1 and not diffs and c["timed_err"] == [0, 0] and \
            d["reference"]["timed_err"] == [0, 0] and sm["timed_err"] == [0, 0]
        bad += not ok
        line = (f"{a}: {'same verdicts as step A' if ok else 'NOT AS STEP A'}; set bits " +
                ", ".join(f"{k} {len(c[k])}" for k in want) + f"; read check {c['readcheck']}; timed_err "
                f"{c['timed_err']}, reference {d['reference']['timed_err']}; reference's own sets: valid "
                f"{len(d['reference']['valid_dec'])}+{len(d['reference']['valid_enc'])}, accept "
                f"{len(d['reference']['accept'])}, malformed {len(d['reference']['malformed'])}")
        if diffs:
            line += f"; differs (board only, step A only): {diffs}"
        lines.append(line)
        print(line, flush=True)
    open(f"{OUT}/compare.txt", "w").write("\n".join(lines) + "\n")
    held = {c[0] for c in onepb.read_configs() if os.path.exists(os.path.join(onepb.HELD, "configs.txt"))
            and c[0] in {ln.split()[0] for ln in open(os.path.join(onepb.HELD, "configs.txt")) if ln.split("#")[0].strip()}}
    with open(f"{OUT}/expected-sets.json", "w") as fh:
        json.dump(dict(exp, configs={k: v for k, v in exp["configs"].items() if k not in held}), fh, indent=1)
    if held:
        with open(f"{OUT}/held-expected-sets.json", "w") as fh:
            json.dump({"configs": {k: v for k, v in exp["configs"].items() if k in held}}, fh, indent=1)
    # the pins its verdicts were made at, beside each file (committed as bench/expected-sets.pins.json and
    # held/expected-sets.pins.json; not test sources: lab/tools/preflight.py check 4b compares them with the tree's)
    pins = config_pins(KIND)
    with open(f"{OUT}/expected-sets.pins.json", "w") as fh:
        json.dump({k: v for k, v in sorted(pins.items()) if k in exp["configs"] and k not in held}, fh, indent=1)
        fh.write("\n")
    if held:
        with open(f"{OUT}/held-expected-sets.pins.json", "w") as fh:
            json.dump({k: v for k, v in sorted(pins.items()) if k in exp["configs"] and k in held}, fh, indent=1)
            fh.write("\n")
    print(f"hostrun: {len(rec) - bad} of {len(rec)} configurations as step A")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
