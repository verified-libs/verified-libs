#!/usr/bin/env python3
"""The proof that run-crypto.py stops at the first run whose digests are not the expected ones (tools-v1.21.35), without
a board: the real script, with its probe calls answered by a stand-in that keeps the selection words and gives back a
result block made for the image asked for, right or with one fault.

  tools-v1.21.35-katstop.py TREE BEFORE AFTER BOARD WORK
      TREE    a built tree of the kind (kinds/crypto/build/v2/BOARD with two bundles or more, build/gen)
      BEFORE  the tools' checkout before the change; AFTER the one with it; WORK a new directory
  tools-v1.21.35-katstop.py runner ARGS...     (internal: VL_CRYPTO_RUNNER's form, the environment names the rest)

Cases, each with the script before and after: no fault (the same run files byte for byte and the same end); one set's
fold wrong; one set's count wrong; one timed digest wrong; the reference's own digest wrong. Then crypto-board.sh with
the fold fault in the second bundle and one more bundle after it: the board stops, W/STOP names what differs, the
third bundle is not written. Prints one line per case; exit 0 when every one is as expected."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import types

ME = os.path.abspath(__file__)


def runner(args):
    tree, tools, state = os.environ["KS_TREE"], os.environ["KS_TOOLS"], os.environ["KS_STATE"]
    fault = json.loads(os.environ.get("KS_FAULT") or "{}")     # {"bundle":, "nth":, "what":}
    spec = importlib.util.spec_from_file_location("run_crypto", os.path.join(tools, "kinds/crypto/bench/run-crypto.py"))
    rc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rc)
    rc.KIND = os.path.join(tree, "kinds/crypto")
    exp = json.load(open(os.path.join(rc.KIND, "build/gen/kat_expected.json")))["sets"]
    board = args[0]
    bid = {"nrf5340": 1, "stm32g0b1": 2, "stm32g474": 3, "stm32h723": 4, "samd20": 5, "rp2350": 6}[board]
    sel, seen, tick = {}, {"bundle": None, "n": 0}, [0]
    src = os.path.join(rc.KIND, "build/v2", board)
    if "--from" in args:
        src = args[args.index("--from") + 1]
    held = lambda: open(state).read().split()[-1:] if os.path.exists(state) else []     # noqa: E731

    def block():
        seen["n"] += 1
        hit = fault and held() == [str(fault["bundle"])] and seen["n"] == fault["nth"]
        what = fault["what"] if hit else ""
        w = [rc.RESULT_MAGIC, rc.RESULT_VERSION, 1, 64000000, 32, len(rc.OPS), 2, 120]
        for i, x in enumerate(exp):
            fold = [int(x["fold"][8 * k:8 * k + 8], 16) for k in range(8)]
            if what == "fold" and i == 2:
                fold[7] ^= 1
            w += [x["vectors"] - (1 if what == "count" and i == 3 else 0)] + fold
        for lib in range(2):
            for k in range(2 * len(rc.OPS)):
                w += [1000 + k, 1010 + k, 32 * (1004 + k), 1007 + k, 32]
            w.append(1 if what == ("reference", "timed")[lib] else 0)
        w += [200] * len(rc.OPS) + [0, bid, 0, 5, sel["base"], sel["nonce"]]
        return w

    def probe(a, limit=60, tries=1):
        if a[0] == "verify":
            n = os.path.basename(a[-1])
            seen["bundle"] = str(json.load(open(os.path.join(src, n[:-4] + ".json")))["bundle"]) if n.endswith(".elf") else n
            return (0, "Verification successful") if held() == [seen["bundle"]] else (1, "differs")
        if a[0] == "write" and f"{rc.v2.SELECT_MAGIC:#x}" in a:
            k = a.index(f"{rc.v2.SELECT_MAGIC:#x}")
            sel.update(base=int(a[k + 1], 16), nonce=int(a[k + 3], 16))
        if a[0] == "read" and a[-1] == str(rc.NWORDS):
            return 0, "20000000: " + " ".join(f"{x:08x}" for x in block())
        return 0, ""

    def download(board_, pr, path, what, extra, label, **kw):
        with open(state, "a") as fh:
            fh.write(seen["bundle"] + "\n")
        return "written (stand-in)"
    rc.v2.probe, rc.v2.download, rc.v2.lab_board = probe, download, lambda b: (None, None)
    rc.v2.must = lambda a, what, **kw: probe(a)[1]
    rc.v2.subprocess = types.SimpleNamespace(run=lambda *a, **k: types.SimpleNamespace(stdout="probe-rs stand-in\n"))

    def getrandbits(n):
        tick[0] += 1
        return tick[0]
    rc.random = types.SimpleNamespace(getrandbits=getrandbits)
    rc.time = types.SimpleNamespace(time=lambda: 0.0, sleep=lambda s: None, gmtime=lambda: 0,
                                    strftime=lambda f, t=None: "00:00:00 " if f.startswith("%H") else "2000-01-02T00:00:00Z")
    sys.argv = ["run-crypto.py"] + args
    return rc.main()


def main():
    if sys.argv[1:2] == ["runner"]:
        return runner(sys.argv[2:])
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    tree, before, after, board, work = (os.path.abspath(x) if i != 3 else x for i, x in enumerate(sys.argv[1:]))
    os.makedirs(work)
    run_from = {}
    for name, tools in (("before", before), ("after", after)):     # the script beside the built tree's board code
        run_from[tools] = os.path.join(work, "t-" + name)
        os.makedirs(os.path.join(run_from[tools], "kinds/crypto/bench"))
        shutil.copy(os.path.join(tools, "kinds/crypto/bench/run-crypto.py"), os.path.join(run_from[tools], "kinds/crypto/bench"))
        os.symlink(os.path.join(tree, "firmware"), os.path.join(run_from[tools], "firmware"))
    src = os.path.join(tree, "kinds/crypto/build/v2", board)
    b = sorted(int(f[6:-5]) for f in os.listdir(src) if f.startswith("bundle") and f.endswith(".json"))[:3]
    n = {x: len(json.load(open(os.path.join(src, f"bundle{x}.json")))["images"]) for x in b}
    bad = 0

    def one(name, tools, fault):
        out, state = os.path.join(work, name), os.path.join(work, name + ".writes")
        env = dict(os.environ, KS_TREE=tree, KS_TOOLS=run_from[tools], KS_STATE=state, KS_FAULT=json.dumps(fault) if fault else "")
        r = subprocess.run([sys.executable, "-I", ME, "runner", board, out, "--flash", "--passes", "2", "--wait", "0",
                            "--bundle", f"{b[0]},{b[1]}"], env=env, capture_output=True, text=True)
        if r.stderr:
            print(r.stderr[-1500:])
        files = {f: open(os.path.join(out, f), "rb").read() for f in sorted(os.listdir(out)) if "-pass" in f}
        return r.returncode, r.stdout, files, open(state).read().split()

    def line(ok, text):
        nonlocal bad
        bad += not ok
        print(("ok   " if ok else "BAD  ") + text)
    a, z = one("before-good", before, None), one("after-good", after, None)
    line(a == z or (a[0], a[2], a[3]) == (z[0], z[2], z[3]) == (0, z[2], [str(b[0]), str(b[1])]) and len(z[2]) == 2 * (n[b[0]] + n[b[1]]),
         f"no fault: {len(z[2])} run files byte-identical before and after, 2 writes, exit {z[0]}")
    for what in ("fold", "count", "timed", "reference"):
        fault = {"bundle": b[0], "nth": 5, "what": what}
        a, z = one(f"before-{what}", before, fault), one(f"after-{what}", after, fault)
        stop = [ln for ln in z[1].splitlines() if "STOPPED: " in ln]
        want = "KNOWN ANSWERS DIFFER: " + json.load(open(os.path.join(tree, "kinds/crypto/build/gen/kat_expected.json")))["sets"][
            2 if what == "fold" else 3]["name"] + " (" if what in ("fold", "count") else "TIMED DIGESTS DIFFER"
        kept = [f for f in z[2] if f.startswith("differs-")]
        line(a[3] == [str(b[0]), str(b[1])] and z[0] == 2 and z[3] == [str(b[0])] and len(z[2]) == 5 and len(stop) == 1
             and want in stop[0] and len(kept) == (0 if what in ("fold", "count") else 1),
             f"{what}: before exit {a[0]}, {len(a[3])} writes, {len(a[2])} files; after exit {z[0]}, {len(z[3])} write, {len(z[2])} files; {stop[0][9:] if stop else 'no stop line'}")
    # the board script: three bundles, the fault in the second
    W = os.path.join(work, "w")
    wt = os.path.join(W, f"m-{board}lab")
    os.makedirs(os.path.join(wt, "kinds/crypto/build/v2", board))
    shutil.copytree(os.path.join(after, "kinds/crypto/bench"), os.path.join(wt, "kinds/crypto/bench"))
    shutil.copytree(os.path.join(tree, "kinds/crypto/build/gen"), os.path.join(wt, "kinds/crypto/build/gen"))
    shutil.copy(os.path.join(tree, "kinds/crypto/build.txt"), os.path.join(wt, "kinds/crypto/build.txt"))
    git = ["git", "-C", wt, "-c", "user.name=x", "-c", "user.email=x@x", "-c", "core.hooksPath=/dev/null"]
    for c in (["init", "-q"], ["commit", "-q", "--allow-empty", "-m", "proof"]):
        subprocess.run(git + c, check=True)
    ads = set()
    for x in b:
        m = json.load(open(os.path.join(src, f"bundle{x}.json")))
        ads |= {i["adapter"] for i in m["images"]}
        shutil.copy(os.path.join(src, f"bundle{x}.json"), os.path.join(wt, "kinds/crypto/build/v2", board))
    built = json.load(open(os.path.join(src, "build.json")))
    built["bench_commit"] = built["bench_commit"].replace("+dirty", "")
    json.dump(built, open(os.path.join(wt, "kinds/crypto/build/v2", board, "build.json"), "w"))
    os.makedirs(os.path.join(W, "boards", board + "lab", "log"))
    json.dump({"schema": "board-options/1", "board": board, "time": "2000-01-02T00:00:00Z", "regions": [{"words": []}]},
              open(os.path.join(W, "boards", board + "lab", "log/options.json"), "w"))
    shim, state = os.path.join(work, "shim.py"), os.path.join(work, "w.writes")
    open(shim, "w").write(f"import subprocess, sys\nsys.exit(subprocess.run([sys.executable, '-I', {ME!r}, 'runner'] + sys.argv[1:]).returncode)\n")
    env = dict(os.environ, KS_TREE=wt, KS_TOOLS=run_from[after], KS_STATE=state, VL_CRYPTO_RUNNER=shim,
               KS_FAULT=json.dumps({"bundle": b[1], "nth": 5, "what": "fold"}))
    r = subprocess.run(["bash", os.path.join(after, "lab/tools/model/crypto-board.sh"), W, board + "lab", board, ",".join(sorted(ads))],
                       env=env, capture_output=True, text=True)
    stop = open(os.path.join(W, "STOP")).read().strip() if os.path.exists(os.path.join(W, "STOP")) else "no STOP"
    line(r.returncode == 2 and open(state).read().split() == [str(b[0]), str(b[1])] and "KNOWN ANSWERS DIFFER: " in stop,
         f"crypto-board.sh, bundles {b}, the fault in the second: exit {r.returncode}, written {open(state).read().split()}; W/STOP: {stop}")
    if bad:
        print(r.stdout[-1500:], r.stderr[-800:])
    print(f"katstop: {bad} not as expected")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
