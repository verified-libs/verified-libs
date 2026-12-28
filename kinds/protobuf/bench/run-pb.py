#!/usr/bin/env python3
"""Run the Protocol Buffers kind's images on a board, one image per reset, and write one JSON file per run
(lab/plans/2026-11-29-protobuf-kind.md, step C). As the timers kind's one-context runner (kinds/timers/bench/run-cost.py),
with the pools kind's functions imported and not changed: the probe calls, board table, lock and lab table of version 2
(firmware/nrf5340-rb-bench/run-one.py, through it), the Pico 2's writes in parts (write_parts) and its XIP cache, and
the read of a result block. Only the result block (pbdecode.py), the smoke and the run file are this kind's. The
images and bundles are built first, without a board: bash bench/pbbuild.sh table BOARD.

Usage (on lib-lab1, through the queue):
  run-pb.py BOARD OUTDIR [--bundle N[,N...]] [--flash] [--passes N] [--smoke]
            [--adapter A[,A...]] [--place P[,P...]] [--wait S] [--max-wait S] [--from DIR]

  --bundle   these bundles of the board, in this order (default: all)
  --flash    a bundle that is not on the board is written to it (one flash write per bundle, counted in run.log).
             Without --flash nothing is written: the bundle must be on the board already, which is checked by
             comparing the flash with the bundle. On the Pico 2 a bundle of more than PART_UNITS units is written in
             parts, then compared as a whole.
  --passes   run the images of a bundle N times (default 1): odd passes in the bundle's order, even in reverse
  --smoke    every image runs M1 and M2, 16 calls (the run number's low byte, pbmain.c SMOKE_MODE); mode "smoke"
  --adapter  these configurations only (names as in ../configs.txt)
  --place    these placements only
  --wait     seconds off the probe after the reset (default 5): an attach stops the cycle counter. A run not finished
             at the first look is thrown away and repeated with twice the wait, as run-cost.py.
  --max-wait the longest wait before a read (default: MAX_WAIT_BOARD, else version 2's MAX_WAIT, 400 s)
  --from     where the bundles are (default ../build/p1/BOARD)

A run file is written only if the address and the run number are the ones asked for, the image says it is done, it
ran the mode asked for, and the cycle counter ran. A timed call with a wrong result (timed_err, the configuration's or
the reference's) makes the run file "invalid", and the run counts as giving no file ("NO RUN FILE", exit 1). The four
sets, the read check, the guards and the controls are judged afterwards from the run files (bench/pbrecords.py), not
here: a control is built to break.

OUTDIR gets run.log, build.json, bundle<N>.json and <adapter>-p<placement>-pass<P>.json for each run (schema
"protobuf-bench-run/1"; cycles are the board's time_call() counts as read; the board's counter-read overhead is in the
file, read_overhead, and subtracted by the records tool).
Environment: PROBE, VL_BOARD_LOCKED as run-one.py.
Exit: 0 every run gave a file, 1 not, 2 the probe or the board failed (STOPPED).
"""
import fcntl
import importlib.util
import json
import os
import random
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
REPO = os.path.normpath(os.path.join(KIND, "../.."))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pd = _load("pb_decode", os.path.join(HERE, "pbdecode.py"))
rp = _load("run_pools", os.path.join(REPO, "kinds", "pools", "bench", "run-pools.py"))   # write_parts, read_words
v2 = rp.v2

SCHEMA = "protobuf-bench-run/1"
NWORDS = pd.WORDS
# as run-cost.py: the Pico 2 with the cache off is the slowest
MAX_WAIT_BOARD = {"rp2350": 1200.0}


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in v2.BOARD or args[1].startswith("-"):
        sys.exit(__doc__)
    board, outdir, args = args[0], args[1], args[2:]
    flash, passes, smoke, wait, bundles, adapters, places, max_wait = False, 1, False, 5.0, None, None, None, None
    src = os.path.join(KIND, "build/p1", board)
    while args:
        a = args.pop(0)
        if a == "--flash":
            flash = True
        elif a == "--passes" and args:
            passes = int(args.pop(0))
        elif a == "--smoke":
            smoke = True
        elif a == "--bundle" and args:
            bundles = [int(n) for n in args.pop(0).split(",")]
        elif a == "--adapter" and args:
            adapters = set(args.pop(0).split(","))
        elif a == "--place" and args:
            places = {int(p) for p in args.pop(0).split(",")}
        elif a == "--wait" and args:
            wait = float(args.pop(0))
        elif a == "--max-wait" and args:
            max_wait = float(args.pop(0))
        elif a == "--from" and args:
            src = args.pop(0)
        else:
            sys.exit(__doc__)
    if bundles is None:
        bundles = sorted(int(m.group(1)) for m in (re.fullmatch(r"bundle(\d+)\.json", f) for f in os.listdir(src)) if m)
    mans = [json.load(open(os.path.join(src, f"bundle{n}.json"))) for n in bundles]
    built = json.load(open(os.path.join(src, "build.json")))
    if not mans or any(m["board"] != board or m.get("kind") != "protobuf" for m in mans) or built["board"] != board:
        sys.exit(f"{src}: no Protocol Buffers bundles of {board}")
    if any(m["result_bytes"] != 4 * NWORDS for m in mans):
        sys.exit(f"{src}: the images' result block is not the {4 * NWORDS} bytes this script reads")
    if any(int(m["select_magic"], 16) != v2.SELECT_MAGIC for m in mans):
        sys.exit(f"{src}: the bundles' selection magic is not version 2's")
    if board == "samd20":   # OpenOCD stand-in for probe-rs, as run-one.py
        os.environ["PATH"] = os.path.join(REPO, "firmware/common/samd20/bin") + os.pathsep + os.environ["PATH"]
    lab_name, lab_probe = v2.lab_board(board)
    sel_probe = os.environ.get("PROBE") or lab_probe
    lock_dir = os.path.expanduser("~/vl-dev")
    if lab_name and os.path.isdir(lock_dir) and os.environ.get("VL_BOARD_LOCKED") != "1":
        lock = open(os.path.join(lock_dir, lab_name + ".lock"), "w")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print(f"{board}: busy ({lock.name} is held by another run)", file=sys.stderr)
            sys.exit(2)
    pr = ["--chip", v2.BOARD[board][0]] + (["--probe", sel_probe] if sel_probe else [])
    os.makedirs(outdir, exist_ok=True)
    log = open(os.path.join(outdir, "run.log"), "a")

    def say(msg):
        line = time.strftime("%H:%M:%S ", time.gmtime()) + msg
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    probe_rs = v2.subprocess.run(["probe-rs", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    with open(os.path.join(outdir, "build.json"), "w") as fh:
        json.dump(built, fh, indent=1)
    if max_wait is None:
        max_wait = MAX_WAIT_BOARD.get(board, v2.MAX_WAIT)
    state = {"wait": wait, "waits": {}, "bad": 0, "runs": 0, "writes": 0, "max_wait": max_wait}
    say(f"{board}: Protocol Buffers bundles {bundles} from {src} ({built['bench_commit']}), {passes} passes"
        f"{', smoke (M1 and M2, 16 calls)' if smoke else ''}, waits {wait:g} to {max_wait:g} s, {probe_rs}")
    try:
        for man in mans:
            images = [im for im in man["images"] if (adapters is None or im["adapter"] in adapters)
                      and (places is None or im["place"] in places)]
            name = f"bundle {man['bundle']}"
            if not images:
                say(f"{name}: no image asked for, left out")
                continue
            elf = os.path.join(src, os.path.basename(man["bundle_elf"]))
            t0 = time.time()
            rc, out = v2.probe(["verify"] + pr + [elf], limit=600)
            if rc == 0 and "Verification successful" in out:
                say(f"{name}: on the board ({time.time() - t0:.0f} s to compare), nothing written")
            elif not flash:
                raise v2.ProbeError(f"{name} is not on the board (or could not be compared; --flash writes it): {out.strip()[-200:]}")
            else:
                t0 = time.time()
                if board == "rp2350" and man["flash_pages_written"] > rp.PART_UNITS:
                    rp.write_parts(elf, pr, outdir, name, say)
                else:
                    out = v2.download(board, pr, elf, name, ["--preverify"], f"{name}: flash write", limit=900)
                rc, out2 = v2.probe(["verify"] + pr + [elf], limit=600)
                if rc != 0 or "Verification successful" not in out2:
                    raise v2.ProbeError(f"{name}: written, but the flash is not the bundle: {out2.strip()[-200:]}")
                state["writes"] += 1
                say(f"{name}: FLASH WRITE {state['writes']} of this run, {man['flash_pages_written']} units of {man['unit']} bytes, "
                    f"{time.time() - t0:.0f} s, compared after: the bundle")
                if board == "rp2350":
                    for _ in range(30):
                        if v2.probe(["read"] + pr + ["b32", f"{v2.RESULTS:#x}", "1"], limit=20)[0] == 0:
                            break
                        time.sleep(5)
            with open(os.path.join(outdir, f"bundle{man['bundle']}.json"), "w") as fh:
                json.dump(man, fh, indent=1)
            for p in range(1, passes + 1):
                for im in (images if p % 2 else images[::-1]):
                    run(board, pr, man, built, im, p, outdir, state, say, probe_rs, smoke)
    except v2.ProbeError as e:
        say(f"STOPPED: {e}")
        say(f"{state['runs']} runs, {state['bad']} without a file, {state['writes']} flash writes")
        return 2
    say(f"done: {state['runs']} runs, {state['bad']} without a file, {state['writes']} flash writes, wait {state['wait']:g} s")
    return 1 if state["bad"] else 0


def run(board, pr, man, built, im, p, outdir, state, say, probe_rs, smoke):
    sel, base = int(man["select_addr"], 16), int(im["base"], 16)
    res_addr = int(man["results_addr"], 16)
    what = f"{im['adapter']} p{im['place']} {im['base']}"
    want = "smoke" if smoke else "series"
    state["runs"] += 1
    rec, attempt, failures, d = None, 0, 0, None
    waits = state["waits"]
    while rec is None and failures < 3 and waits.get(im["adapter"], state["wait"]) <= state["max_wait"]:
        attempt += 1
        w = waits.get(im["adapter"], state["wait"])
        nonce = random.getrandbits(32)
        nonce = (nonce & ~0xFF) | pd.SMOKE_MODE if smoke else (nonce if nonce & 0xFF != pd.SMOKE_MODE else nonce ^ 1)
        t0 = time.time()
        v2.must(["write"] + pr + ["b32", f"{sel:#x}", f"{v2.SELECT_MAGIC:#x}", f"{base:#x}", f"{~base & 0xFFFFFFFF:#x}", f"{nonce:#x}"],
                f"{what}: selection", limit=30, tries=3)
        # "not finished" (done and clock_hz), two words after the selection, as run-one.py and run-pools.py: the STM32H7
        # can lose the last RAM words written before a reset (common/select.h; its RAM's ECC is per 64 bits), and then
        # it is these and not the selection. One word was not enough there (2026-11-30, the H723's first smoke: every
        # image read run number 0).
        v2.must(["write"] + pr + ["b32", f"{res_addr + 8:#x}", "0", "0"], f"{what}: clearing the results", limit=30, tries=3)
        if board == "rp2350":   # the XIP cache on before the start, as run-pools.py run()
            v2.must(["write"] + pr + ["b32", rp.XIP_CTRL_SET, rp.XIP_CTRL_EN], f"{what}: XIP cache on", limit=30, tries=3)
            v2.probe(["write"] + pr + ["b32", "0xE000ED0C", "0x05FA0004"], limit=20)
        else:
            v2.must(["reset"] + pr, f"{what}: reset", limit=60, tries=3)
        time.sleep(w)
        rc, out = v2.probe(["read"] + pr + ["b32", f"{res_addr:#x}", str(NWORDS)], limit=60)
        words = rp.read_words(out) if rc == 0 else []
        took = time.time() - t0
        try:
            d = pd.decode(words)
        except ValueError as e:
            why, failures = str(e), failures + 1
        else:
            if d["done"] != 1:
                why, waits[im["adapter"]] = "not finished", w * 2
            elif d["image_base"] != base or d["nonce"] != nonce:
                why, failures = f"not this start: image {d['image_base']:#x}, run number {d['nonce']:#x}", failures + 1
            elif pd.mode(d) != want:
                why, failures = f"the image ran mode {pd.mode(d)}, not {want}", failures + 1
            else:
                rec = record(board, d, im, man, built, nonce, took, w, attempt, p, probe_rs, want)
                state.setdefault("finished", set()).add(w)
                waits[im["adapter"]], state["wait"] = w, min(state["finished"])
                break
        say(f"{what}: {why} after {w:g} s (attempt {attempt})")
    if rec is None or rec.get("invalid"):
        state["bad"] += 1
        say(f"{what} pass {p}: NO RUN FILE" + (f" ({rec['invalid']})" if rec else ""))
        if rec:   # kept beside, for the reviewer, under a name no records tool reads
            with open(os.path.join(outdir, f"invalid-{im['adapter']}-p{im['place']}-pass{p}.json"), "w") as fh:
                json.dump(rec, fh, indent=1)
        return
    with open(os.path.join(outdir, f"{im['adapter']}-p{im['place']}-pass{p}.json"), "w") as fh:
        json.dump(rec, fh, indent=1)
    c = d["configuration"]
    k = "on/reading/decode"
    s, b = c["cycles"].get(k), d["reference"]["cycles"].get(k)
    say(f"{what} pass {p}: M1 decode, cache on: min {s['min'] if s else 'none'} cycles, reference "
        f"{b['min'] if b else 'none'}; guards broken {c['guard_broken']}, read check {c['readcheck']}, {took:.1f} s")


def record(board, d, im, man, built, nonce, took, wait, attempt, p, probe_rs, want):
    rec = {"schema": SCHEMA, "result_version": pd.VERSION, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "host": os.uname().nodename, "board": v2.BOARD[board][1], "core": v2.BOARD[board][2], "board_id": d["board_id"],
           "board_decoded": rp.BOARD_IDS.get(d["board_id"], str(d["board_id"])), "code_location": "flash",
           "kind": "protobuf", "mode": want, "bench_commit": built["bench_commit"], "toolchain_image": built["toolchain_image"],
           "adapter": im["adapter"], "lang": im.get("kind"), "name": im["name"], "place": im["place"],
           "slot": {k: im[k] for k in ("segment", "offset", "slot_bytes") if k in im},
           "image_base": f"{d['image_base']:#010x}", "image_bytes": im["bytes"], "fw_sha256": im["sha256"],
           "image_sha256": im["image_sha256"], "fixed_sha256": man["fixed_sha256"],
           "boot_image_sha256": man["boot_image_sha256"], "bundle": man.get("bundle"), "bundle_sha256": man["bundle_sha256"],
           "vectors_sha256": man["vectors_sha256"], "gen_sha256": man["gen_sha256"],
           "far_bytes": man.get("far_bytes", 0), "layout": man.get("layout"), "guards": im.get("guards"),
           "run_number": f"{nonce:#010x}", "pass": p, "attempt": attempt, "wait_s": wait, "seconds": round(took, 2),
           "probe_rs": probe_rs, "clock_hz": d["clock_hz"], "read_overhead": d["read_overhead"],
           "empty_call_min": d["empty_call_min"], "result": d}
    if d["dwt_stalls"]:
        rec["invalid"] = f"cycle counter stalled ({d['dwt_stalls']:#x})"
    elif any(d["configuration"]["timed_err"]) or any(d["reference"]["timed_err"]):
        rec["invalid"] = (f"timed calls with a wrong result: {d['configuration']['timed_err']}, reference "
                          f"{d['reference']['timed_err']} (first {d['configuration']['first_err'] or d['reference']['first_err']:#x})")
    return rec


if __name__ == "__main__":
    sys.exit(main())
