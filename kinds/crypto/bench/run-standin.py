#!/usr/bin/env python3
"""A stand-in for run-crypto.py, without a board (the kind's chain in a scratch clone, as the skeleton's runner runs its
own). The same arguments and the same output: per run a file as run-crypto.py's record() writes it, its numbers made
up but fixed (per operation of length L: the baseline's mean 100 + 20 L + the placement / 100, the configuration's
150 + 15 L + the placement / 10, cache on a tenth lower; its known-answer sets the expected ones of build/gen/
kat_expected.json, so they pass (an AEAD image's of kat_aead_expected.json, for a library that takes everything: both
buffer forms, a key setup, a streamed form, output zeroed after a refused tag); a context of 112 bytes and a stack of 200 bytes per operation; their date
VL_STANDIN_DATE's when set), run.log, build.json and bundle<N>.json in OUTDIR, and the last line
"done: N runs, 0 without a file, W flash writes, wait S s". A bundle is "written" when --flash is given and the
stand-in board (a file beside OUTDIR: .standin-<board>) does not hold it yet: one write, counted as run-crypto.py counts.
crypto-board.sh runs it in place of run-crypto.py when VL_CRYPTO_RUNNER names it. No probe is touched.
Usage: run-standin.py BOARD OUTDIR [--bundle N[,N...]] [--flash] [--passes N] [--adapter A[,A...]] [--only K]
       [--wait S] [--from DIR]"""
import importlib.util
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location("run_crypto", os.path.join(HERE, "run-crypto.py"))
rs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rs)   # record(), NWORDS, CACHE, SCHEMA, the board table (rs.v2.BOARD)


def stat(mean, n):
    return {"min": int(mean) - 1, "max": int(mean) + 2, "mean": round(mean, 3), "first": int(mean) + 2, "count": n}


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in rs.v2.BOARD or args[1].startswith("-"):
        sys.exit(__doc__)
    board, outdir, args = args[0], args[1], args[2:]
    flash, passes, only, wait, bundles, adapters = False, 1, None, 5.0, None, None
    src = os.path.join(KIND, "build/v2", board)
    while args:
        a = args.pop(0)
        if a == "--flash":
            flash = True
        elif a == "--passes" and args:
            passes = int(args.pop(0))
        elif a == "--only" and args:
            only = int(args.pop(0))
        elif a == "--bundle" and args:
            bundles = [int(n) for n in args.pop(0).split(",")]
        elif a == "--adapter" and args:
            adapters = set(args.pop(0).split(","))
        elif a == "--wait" and args:
            wait = float(args.pop(0))
        elif a == "--from" and args:
            src = args.pop(0)
        else:
            sys.exit(__doc__)
    if bundles is None:
        bundles = sorted(int(f[6:-5]) for f in os.listdir(src) if f.startswith("bundle") and f.endswith(".json"))
    mans = [json.load(open(os.path.join(src, f"bundle{n}.json"))) for n in bundles]
    built = json.load(open(os.path.join(src, "build.json")))
    os.makedirs(outdir, exist_ok=True)
    log = open(os.path.join(outdir, "run.log"), "a")

    def say(msg):
        line = time.strftime("%H:%M:%S ", time.gmtime()) + msg
        print(line, flush=True)
        log.write(line + "\n")

    with open(os.path.join(outdir, "build.json"), "w") as fh:
        json.dump(built, fh, indent=1)
    held = os.path.join(os.path.dirname(os.path.abspath(outdir)), f".standin-{board}")
    runs = writes = 0
    say(f"{board}: crypto bundles {bundles} from {src} ({built['bench_commit']}), {passes} passes, stand-in (no probe)")
    for man in mans:
        images = [im for im in man["images"] if adapters is None or im["adapter"] in adapters]
        images = images[:only] if only else images
        if not images:
            continue
        on = open(held).read().strip() if os.path.exists(held) else ""
        if on != man["bundle_sha256"]:
            if not flash:
                say(f"STOPPED: bundle {man['bundle']} is not on the board (stand-in; --flash writes it)")
                say(f"{runs} runs, 0 without a file, {writes} flash writes")
                return 2
            open(held, "w").write(man["bundle_sha256"])
            writes += 1
            say(f"bundle {man['bundle']}: FLASH WRITE {writes} of this run (stand-in)")
        with open(os.path.join(outdir, f"bundle{man['bundle']}.json"), "w") as fh:
            json.dump(man, fh, indent=1)
        for p in range(1, passes + 1):
            for im in (images if p % 2 else images[::-1]):
                runs += 1
                nonce = random.getrandbits(32)
                bid = {"nrf5340": 1, "stm32g0b1": 2, "stm32g474": 3, "stm32h723": 4, "samd20": 5, "rp2350": 6}[board]
                if rs.aead(man):
                    long = man["family"] == "aead-long"     # the primitives of AES
                    prim = next(x[5:] for ln in open(os.path.join(KIND, "build.txt")) if ln.split("\t")[0] == im["adapter"]
                                for x in ln.rstrip("\n").split("\t") if x.startswith("prim="))
                    e = next(x for x in json.load(open(os.path.join(KIND, "build", "gen", "kat_aead_expected.json")))["primitives"] if x["primitive"] == prim)
                    head = {"done": 1, "clock_hz": 64000000, "primitive": e["primitive"], "ctx_bytes": 112, "stream_bytes": 200, "refused": 2,
                            "version": 2 if long else 1, "not_timed": [], "fields": {"key_lens": 28 if long else 16, "nonce_lens": 0x3F80 if prim == "aes-ccm" else 0xFFFFFFFF if long else 4096, "tag_lens": 0x15550 if prim == "aes-ccm" else 65536, "buffers": 0, "tag_check": 0, "after_refusal": 2,
                                       "null_len0_ok": 0, "flags": 0}, "block_found": 1, "vectors_sha256": e["vectors_sha256"], "kat_bad": 0,
                            "kat": [{"cases": x["vectors"], "fold": x["fold"]} for x in e["sets"]], "first_setup": 900,
                            "stack": {op: 300 for op in rs.AEAD_OPS}, "dwt_stalls": 0, "board_id": bid, "overhead": 0,
                            "empty_call_raw_min": 5, "image_base": int(im["base"], 16), "nonce": nonce}
                    ops = [dict(stat((400 + im["place"] / 10 + 20 * x["bytes"]) * f, x["calls"]), fold=x["fold"]) if x else None
                           for f in (1.0, 0.9) for x in (e["timed"].get(op) for op in rs.AEAD_OPS)]
                    base = [stat(n * f, 8) for f in (1.0, 0.9) for n in (3000, 20000)]
                    rec = rs.record_aead(board, head, ops, base, im, man, built, nonce, 1.0, wait, 1, p, "stand-in (no probe)")
                    if os.environ.get("VL_STANDIN_DATE"):
                        rec["time"] = os.environ["VL_STANDIN_DATE"] + rec["time"][10:]
                    with open(os.path.join(outdir, f"{im['adapter']}-p{im['place']}-pass{p}.json"), "w") as fh:
                        json.dump(rec, fh, indent=1)
                    say(f"{im['adapter']} p{im['place']} {im['base']} pass {p}: stand-in run")
                    continue
                exp = json.load(open(os.path.join(KIND, "build", "gen", "kat_expected.json")))["sets"]
                head = {"done": 1, "clock_hz": 64000000, "runs": 32, "dwt_stalls": 0, "ctx_bytes": 112,
                        "kat": [{"cases": x["vectors"], "fold": x["fold"]} for x in exp],
                        "stack": {op: 200 for op in rs.OPS},
                        "board_id": bid,
                        "overhead": 0, "empty_call_raw_min": 5, "image_base": int(im["base"], 16), "nonce": nonce}
                libs = []
                lens = {op: int(op.split(":")[1].split("/")[0]) for op in rs.OPS}
                for k, (lname, m0, per) in enumerate((("baseline", 100 + im["place"] / 100, 20), (im["name"], 150 + im["place"] / 10, 15))):
                    libs.append({"name": lname, "errors": 0,
                                 "results": {f"{op}/cache_{c}": stat((m0 + per * lens[op]) * (0.9 if c == "on" else 1.0), 32)
                                             for c in rs.CACHE for op in rs.OPS}})
                rec = rs.record(board, head, libs, im, man, built, nonce, 1.0, wait, 1, p, "stand-in (no probe)")
                if os.environ.get("VL_STANDIN_DATE"):   # the runs' date (YYYY-MM-DD; the runner's two measurements)
                    rec["time"] = os.environ["VL_STANDIN_DATE"] + rec["time"][10:]
                with open(os.path.join(outdir, f"{im['adapter']}-p{im['place']}-pass{p}.json"), "w") as fh:
                    json.dump(rec, fh, indent=1)
                say(f"{im['adapter']} p{im['place']} {im['base']} pass {p}: stand-in run")
    say(f"done: {runs} runs, 0 without a file, {writes} flash writes, wait {wait:g} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
