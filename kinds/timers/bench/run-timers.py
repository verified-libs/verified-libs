#!/usr/bin/env python3
"""Run the timers concurrency series' images on a board, one image per reset,
and write one JSON file per run (lab/plans/2026-11-28-timers-step2-boards.md,
2.1 and 4). As the pools concurrency series' runner
(kinds/pools-isr/run-isr.py), whose start, read and stall-read functions are
imported and not changed (and through it the first series' probe calls,
board table, lock and lab table, the Pico 2's writes in parts and its XIP
cache); only the result block (decode.py), the bundle check and the run file
are this series'. The images and the bundle are built first, without a
board: bash bench/onebuild.sh BOARD.

Usage (on lib-lab1, through the queue):
  run-timers.py BOARD OUTDIR [--flash [--boot]] [--smoke | --n1] [--adapter A[,A...]] [--wait S] [--poll S] [--stall N]
                [--grace S] [--max-wait S] [--from DIR]

  --flash     the bundle is written if it is not on the board (one flash
              write, counted in run.log). Without --flash nothing is written.
              The bundle holds the images only, not the boot stub
              (build.py bundle_images): the stub on the board must be the
              bundle's (boot.elf), which is verified first, zero-write; if it
              is not, the run stops and nothing is written.
  --boot      with --flash: a boot stub on the board that is not the bundle's
              is written too (one more flash write, counted): for a board that
              has never held our bundles (kinds/timers/repeat.sh). Without it
              the run stops, as on the lab's boards, where the stub is shared by
              every bundle and must not be written again.
  --smoke     every image sweeps N = 1 only (the run number's low byte, main.c
              SMOKE_MODE); the run files say so (mode "smoke")
  --n1        the same sweep of N = 1 only, as a series; the run files say mode
              "n1" (the Pico 2's series from 2026-11-28 to tools-v1.21.50. From
              tools-v1.21.51 its image itself sweeps N = 1 thinned with the cache
              off, and N = 1, 10 and 100 at every place with it on: main.c)
  --adapter, --wait, --poll, --stall, --grace, --max-wait: as run-isr.py. Every look's trial counters are kept
              in the run file (progress), with the seconds since the start: the image sweeps each scenario's cases
              base by base, N = 1, 10 and 100 in that order; the N being swept is read from
              the image's started[] at each look (n_index), so the rate of each N shows in them (a rate run:
              a short --poll)
  --from      where the bundle is (default build/b400/BOARD)

OUTDIR gets run.log, build.json and bundle<N>.json and <adapter>.json for
each run (schema "timers-isr-run/1"). Its "swept" says per cache state the
numbers of pending alarms and the step between the places tried (decode.py);
its "irq_wait_over" what each cache state's longest wait is the longest of.
Environment: PROBE, VL_BOARD_LOCKED as run-one.py.
Exit: 0 every run gave a file, 1 not, 2 the probe or the board failed.
"""
import fcntl
import importlib.util
import json
import os
import random
import re
import socket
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


td = _load("timers_decode", os.path.join(HERE, "decode.py"))
ri = _load("run_isr", os.path.join(REPO, "kinds", "pools-isr", "run-isr.py"))   # start, read, stall_read; rp, v2
v2, rp = ri.v2, ri.rp

SCHEMA = "timers-isr-run/1"
NWORDS = td.words_needed()
HEAD, PER = td.head_words()
SMOKE_MODE = 0x53
# The debugger's vector catch: a probe may set DEMCR's vector-catch bits for the faults when it attaches. Then a
# HardFault halts the core (DHCSR.S_HALT, DFSR.VCATCH) until the host next touches it, and a run with crashes waits
# a look's interval per crash (the G474 smoke at 2ffa3e3: 147 crashes, about 26 minutes). The runner clears the
# bits after every start, and at every look a core found halted by a vector catch is cleared, resumed and counted.
# On the Cortex-M0+ only the debugger can write DEMCR, so this is the host's part on every board.
DHCSR, DFSR, DEMCR, DCRSR, DCRDR = 0xE000EDF0, 0xE000ED30, 0xE000EDFC, 0xE000EDF4, 0xE000EDF8
S_HALT, S_REGRDY, VCATCH = 1 << 17, 1 << 16, 1 << 3
REG_XPSR = 16   # DCRSR REGSEL of xPSR
VC_FAULTS = {"stm32g0b1": 0x400, "samd20": 0x400,        # Cortex-M0+: VC_HARDERR
             "nrf5340": 0xFF0, "rp2350": 0xFF0,          # Cortex-M33: VC_MMERR .. VC_HARDERR, VC_SFERR
             "stm32g474": 0x7F0, "stm32h723": 0x7F0}     # Cortex-M4, M7: VC_MMERR .. VC_HARDERR
EXPECTED = {"control": ("caught",), "ours": ("pass",), "within": ("pass",)}


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in v2.BOARD or args[1].startswith("-"):
        sys.exit(__doc__)
    board, outdir, args = args[0], args[1], args[2:]
    flash, boot_w, smoke, n1, wait, max_wait, adapters = False, False, False, False, 10.0, 14400.0, None
    poll, stall, grace = 10.0, 3, 900.0
    src = os.path.join(KIND, "build/b400", board)
    while args:
        a = args.pop(0)
        if a == "--flash":
            flash = True
        elif a == "--boot":
            boot_w = True
        elif a == "--smoke":
            smoke = True
        elif a == "--n1":
            smoke, n1 = True, True
        elif a == "--adapter" and args:
            adapters = set(args.pop(0).split(","))
        elif a == "--wait" and args:
            wait = float(args.pop(0))
        elif a == "--max-wait" and args:
            max_wait = float(args.pop(0))
        elif a == "--poll" and args:
            poll = float(args.pop(0))
        elif a == "--stall" and args:
            stall = int(args.pop(0))
        elif a == "--grace" and args:
            grace = float(args.pop(0))
        elif a == "--from" and args:
            src = args.pop(0)
        else:
            sys.exit(__doc__)
    names = [f for f in os.listdir(src) if re.fullmatch(r"bundle\d+\.json", f)]
    if len(names) != 1:
        sys.exit(f"{src}: {len(names)} bundles, one expected")
    man = json.load(open(os.path.join(src, names[0])))
    built = json.load(open(os.path.join(src, "build.json")))
    if man["board"] != board or man.get("kind") != "timers-isr" or built["board"] != board:
        sys.exit(f"{src}: no timers-isr bundle of {board}")
    if man["result_bytes"] != 4 * NWORDS:
        sys.exit(f"{src}: the images' result block is not the {4 * NWORDS} bytes decode.py reads")
    if adapters and adapters - {im["adapter"] for im in man["images"]}:
        sys.exit(f"not in the bundle: {sorted(adapters - {im['adapter'] for im in man['images']})}")
    if board == "samd20":   # OpenOCD stand-in for probe-rs, as run-one.py
        os.environ["PATH"] = os.path.join(rp.RB, "../common/samd20/bin") + os.pathsep + os.environ["PATH"]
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
    state = {"wait": wait, "max_wait": max_wait, "poll": poll, "stall": stall, "grace": grace, "src": src,
             "bad": 0, "runs": 0, "writes": 0, "unexpected": 0, "stopped": 0, "smoke": smoke, "n1": n1, "board": board,
             "catches": 0}
    images = [im for im in man["images"] if adapters is None or im["adapter"] in adapters]
    name = f"bundle {man['bundle']}"
    say(f"{board}: timers-isr {name} from {src} ({built['bench_commit']}), {len(images)} images"
        f"{', N = 1 only (n1)' if n1 else ', smoke (N = 1)' if smoke else ''}, {probe_rs}")
    try:
        # the boot stub: the bundle does not hold it; the one on the board must be this one (zero-write)
        boot = os.path.join(src, os.path.basename(man["boot_elf"]))
        rc, out = v2.probe(["verify"] + pr + [boot], limit=120)
        if rc == 0 and "Verification successful" in out:
            say("boot stub: on the board, the bundle's")
        elif flash and boot_w:
            out = v2.download(board, pr, boot, "boot stub", ["--preverify"], "the boot stub: flash write", limit=300)
            state["writes"] += 1
            say(f"boot stub: FLASH WRITE {state['writes']} of this run (it was not the bundle's): "
                f"{(out.strip().splitlines() or [''])[-1]}")
        else:
            raise v2.ProbeError(f"the boot stub on the board is not the bundle's (nothing written): {out.strip()[-200:]}")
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
                rc, out = v2.probe(["verify"] + pr + [elf], limit=600)
                if rc != 0 or "Verification successful" not in out:
                    raise v2.ProbeError(f"{name}: written in parts, but the flash is not the bundle: {out.strip()[-200:]}")
            else:
                out = v2.download(board, pr, elf, name, ["--preverify"], f"{name}: flash write", limit=900)
            state["writes"] += 1
            say(f"{name}: FLASH WRITE {state['writes']} of this run, {man['flash_pages_written']} units of {man['unit']} bytes, "
                f"{time.time() - t0:.0f} s: {(out.strip().splitlines() or [''])[-1]}")
            if board == "rp2350":
                for _ in range(30):
                    if v2.probe(["read"] + pr + ["b32", f"{v2.RESULTS:#x}", "1"], limit=20)[0] == 0:
                        break
                    time.sleep(5)
            rc, out = v2.probe(["verify"] + pr + [boot], limit=120)   # the stub is untouched by the write
            if rc != 0 or "Verification successful" not in out:
                raise v2.ProbeError(f"after the write the boot stub is not the bundle's: {out.strip()[-200:]}")
        with open(os.path.join(outdir, f"bundle{man['bundle']}.json"), "w") as fh:
            json.dump(man, fh, indent=1)
        for im in images:
            run(board, pr, man, built, im, outdir, state, say, probe_rs)
    except v2.ProbeError as e:
        say(f"STOPPED: {e}")
        say(f"{state['runs']} runs, {state['bad']} without a file, {state['writes']} flash writes")
        return 2
    say(f"done: {state['runs']} runs, {state['bad']} without a file, {state['writes']} flash writes, "
        f"{state['unexpected']} verdicts not as expected, {state['stopped']} stopped before done")
    return 1 if state["bad"] else 0


def no_catch(board, pr, what):
    """DEMCR without the fault vector-catch bits (read, then written without them); the bits that were set, or None
    if DEMCR could not be read"""
    d = ri.read(pr, DEMCR, 1, what)
    if not d:
        return None
    bits = d[0] & VC_FAULTS[board]
    if bits:
        v2.must(["write"] + pr + ["b32", f"{DEMCR:#x}", f"{d[0] & ~VC_FAULTS[board]:#x}"], f"{what}: DEMCR", limit=30, tries=3)
    return bits


def halted_ipsr(pr, what):
    """the exception number (IPSR) of a halted core, read through DCRSR/DCRDR; None if it could not be read. The
    write of DCRSR and the read of DCRDR are separate probe sessions, and a session may let a halted core run (the
    G474, 2026-11-28): so the value only decides whether to resume, and is used for nothing else."""
    v2.must(["write"] + pr + ["b32", f"{DCRSR:#x}", f"{REG_XPSR:#x}"], f"{what}: DCRSR", limit=30, tries=3)
    h = ri.read(pr, DHCSR, 1, what)
    if not h or not h[0] & S_REGRDY:
        return None
    x = ri.read(pr, DCRDR, 1, what)
    return x[0] & 0x1FF if x else None


def resume_if_caught(board, pr, what):
    """A core halted by a vector catch: the catch cleared (DEMCR), DFSR.VCATCH cleared, the core resumed (DHCSR:
    debug on, halt off). True if it was halted so. A probe may clear DFSR when it attaches (the G474, 2026-11-28:
    DFSR 0 at a halt in the catch), so a halt counts as the catch's if DFSR.VCATCH is set or the core is halted at
    the entry of a fault (IPSR 3 to 6: HardFault, MemManage, BusFault, UsageFault); any other halt is left alone."""
    h = ri.read(pr, DHCSR, 1, what)
    if not h or not h[0] & S_HALT:
        return False
    f = ri.read(pr, DFSR, 1, what)
    if not (f and f[0] & VCATCH):
        ipsr = halted_ipsr(pr, what)
        if ipsr is None or not 3 <= ipsr <= 6:
            return False
    no_catch(board, pr, what)
    v2.must(["write"] + pr + ["b32", f"{DFSR:#x}", f"{VCATCH:#x}"], f"{what}: DFSR", limit=30, tries=3)
    v2.must(["write"] + pr + ["b32", f"{DHCSR:#x}", "0xa05f0001"], f"{what}: resume", limit=30, tries=3)
    return True


def n_index(pr, im, state, what):
    """the N being swept, 0 1 2 for N = 1, 10, 100, or None: from the image's started[] (trial.h, by its address in
    nm.txt), which case_begin sets for the N alarms of a trial: started[5] is set from N = 10 on, started[50] at
    N = 100 (the ids n and n + 1 of main's and the interrupt's start are below 5 at N = 1). A look between a trial's
    clear and its starts reads N = 1; over many looks that is rare."""
    a = ri.var(os.path.join(state["src"], "img", im["adapter"]), "started")
    if a is None:
        return None
    s = ri.read(pr, a, 51, what)
    if len(s) != 51:
        return None
    return 2 if s[50] else 1 if s[5] else 0


def watch(pr, man, im, nonce, state, say, what):
    """As run-isr.py watch(), for this result block: ("done", s), ("stopped", s, trials), ("cap", s, trials),
    ("bad", s, why)."""
    res_addr, base = int(man["results_addr"], 16), int(im["base"], 16)
    t0 = time.time()
    time.sleep(state["wait"])
    last, same, mine, next_log = None, 0, False, t0 + 600
    while True:
        if resume_if_caught(state["board"], pr, what):
            state["catches"] += 1
            if state["catches"] == 1:
                say(f"{what}: the core was halted by a vector catch (a fault in a trial): cleared and resumed; "
                    "further ones are counted")
        w = ri.read(pr, res_addr, HEAD + 4 * PER, what)
        el = time.time() - t0
        if not w:
            return ("bad", el, "the result block could not be read")
        if w[0] == td.MAGIC and w[5] == base and w[6] == nonce:
            mine = True
        if mine:   # the counters at every look, and the N being swept, for the rate per N
            state["progress"].append([round(el, 1)] + [w[HEAD + k * PER] for k in range(4)] + [n_index(pr, im, state, what)])
        if mine and w[2] == 1:
            return ("done", el)
        n = sum(w[HEAD + k * PER] for k in range(4))
        same = same + 1 if n == last else 0
        last = n
        if not mine and el >= state["grace"]:
            return ("bad", el, f"not this start: image {w[5]:#x}, run number {w[6]:#x}")
        if mine and ((n and same >= state["stall"]) or (not n and el >= state["grace"])):
            return ("stopped", el, n)
        if el >= state["max_wait"]:
            return ("cap", el, n)
        if time.time() >= next_log:
            say(f"{what}: {n} trials after {el / 60:.0f} min")
            next_log += 600
        time.sleep(state["poll"])


def run(board, pr, man, built, im, outdir, state, say, probe_rs):
    res_addr = int(man["results_addr"], 16)
    what = f"{im['adapter']} {im['base']}"
    state["runs"] += 1
    rec, attempt, failures, stops = None, 0, 0, []
    while rec is None and failures < 3:
        attempt += 1
        nonce = random.getrandbits(32) & ~0xFF
        nonce |= SMOKE_MODE if state["smoke"] else (0x00 if nonce & 0x100 else 0x01)   # never SMOKE_MODE in a series
        t0 = time.time()
        ri.start(board, pr, man, im, nonce, what)
        state["catches"] = 0
        state["progress"] = []
        bits = no_catch(board, pr, what)
        if bits:
            say(f"{what}: DEMCR had the fault vector catch on ({bits:#x}): cleared")
        got = watch(pr, man, im, nonce, state, say, what)
        took = time.time() - t0
        if got[0] == "bad":
            failures += 1
            say(f"{what}: {got[2]} after {got[1]:.0f} s (attempt {attempt})")
            continue
        if got[0] == "cap":
            say(f"{what}: still running after {got[1]:.0f} s ({got[2]} trials), the guard (--max-wait)")
            break
        words = ri.read(pr, res_addr, NWORDS, what)
        if not words:
            failures += 1
            say(f"{what}: the result block could not be read (attempt {attempt})")
            continue
        res = td.decode(words, im["adapter"])
        info = None
        if got[0] == "stopped":
            info = ri.stall_read(board, pr, im, state, what)
            stops.append({"attempt": attempt, "trials": got[2], "seconds": round(got[1], 1)})
            say(f"{what}: stopped at {got[2]} trials after {got[1]:.0f} s: {info['desc']}, in {info['where']}"
                + (f" ({info['pc_symbol']})" if info.get("pc_symbol") else "") + f" (attempt {attempt})")
            if len(stops) < 2:
                continue   # once more, to see whether it stops at the same trial
            info["starts"] = stops
            state["stopped"] += 1
        rec = record(board, res, im, man, built, nonce, took, state, attempt, probe_rs)
        rec["vector_catches_resumed"] = state["catches"]
        rec["progress"] = {"columns": ["seconds", "S1 cache off", "S2 cache off", "S1 cache on", "S2 cache on",
                                       "N index (0 1 2: N = 1, 10, 100)"],
                           "looks": state["progress"]}
        if info:
            rec["stopped"] = info
        if stops and got[0] == "done":
            rec["earlier_stops"] = stops
    if rec is None:
        state["bad"] += 1
        say(f"{what}: NO RUN FILE")
        return
    with open(os.path.join(outdir, f"{im['adapter']}.json"), "w") as fh:
        json.dump(rec, fh, indent=1)
    notes = []
    for scen, verdict in rec["verdict"].items():
        want = EXPECTED.get(rec["class"][scen])
        if want is not None and verdict not in want:
            notes.append(scen)
    state["unexpected"] += bool(notes)
    r = rec["result"]["r"]
    per = "; ".join(f"{s} ({rec['class'][s]}): {v}" for s, v in rec["verdict"].items())
    waits = "/".join(str(c["irq_wait_cycles"]) for c in r)
    say(f"{what}: {per}; {sum(c['trials'] for c in r)} trials, {sum(c['inside'] for c in r)} inside; longest wait of an "
        f"interrupt (off S1/S2, on S1/S2): {waits} cycles; {rec['seconds']:.0f} s"
        + (f"; {rec['vector_catches_resumed']} vector catches resumed" if rec["vector_catches_resumed"] else "")
        + (f"  <-- NOT AS EXPECTED ({', '.join(notes)})" if notes else ""))


def record(board, res, im, man, built, nonce, took, state, attempt, probe_rs):
    return {"schema": SCHEMA, "kind": "timers-isr", "board": board, "board_id": res["board_id"],
            "board_decoded": rp.BOARD_IDS.get(res["board_id"]), "adapter": im["adapter"], "class": res["class"],
            "mode": "n1" if state["n1"] else "smoke" if state["smoke"] else "series", "n_max": res["n_max"],
            "swept": res["swept"], "irq_wait_over": {c: "every place" if s["step"] == 1 else "the places tried"
                                                     for c, s in res["swept"].items()},
            "bench_commit": built["bench_commit"], "toolchain_image": built["toolchain_image"], "toolchain": built["toolchain"],
            "libs_pinned": built["libs_pinned"], "clock_hz": res["clock_hz"],
            "image_base": im["base"], "image_bytes": im["bytes"], "image_sha256": im["image_sha256"], "fw_sha256": im["sha256"],
            "bundle": man["bundle"], "bundle_sha256": man["bundle_sha256"], "boot_image_sha256": man["boot_image_sha256"],
            "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "host": socket.gethostname(), "probe_rs": probe_rs,
            "attempt": attempt, "wait_s": state["wait"], "seconds": round(took, 1), "run_number": f"{nonce:#010x}",
            "verdict": td.judge(res), "result": res}


if __name__ == "__main__":
    sys.exit(main())
