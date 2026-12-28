#!/usr/bin/env python3
"""Run the cryptographic-primitives kind's benchmark images on a board, one image per reset, and write one JSON file per run, as
kinds/crc/bench/run-crc.py does for the CRC kind (this file is that one, with this kind's result block), by the method
of version 2
(firmware/nrf5340-rb-bench/run-one.py: its probe calls, board table, lock
and lab table are used unchanged; only the result block is this kind's).
The images and bundles are built first, without a board:
bash onebuild.sh table BOARD.

Usage (on lib-lab1):
  run-crypto.py BOARD OUTDIR [--bundle N[,N...]] [--flash] [--passes N]
             [--adapter A[,A...]] [--only K] [--wait S] [--from DIR]
  run-crypto.py decode WORDS-FILE MANIFEST.json ADAPTER PLACEMENT
             (no board: decode a result block read by hand, for a check)

  --bundle   these bundles of the board, in this order (default: all)
  --flash    a bundle that is not on the board is written to it (one flash
             write per bundle, counted in run.log). Without --flash nothing
             is written: the bundle must be on the board already, which is
             checked by comparing the flash with the bundle. On the Pico 2 a
             bundle of more than PART_UNITS units is written in parts
             (write_parts()), then compared as a whole.
  --passes   run the images of a bundle N times (default 1): odd passes in
             the bundle's order, even passes in reverse
  --adapter  these configurations only (names as in ../configs.txt)
  --only     the first K images of each bundle only (a smoke test)
  --wait     seconds off the probe after the reset (default 5): an attach
             stops the cycle counter. A run not finished at the first look
             is thrown away and repeated with a longer wait (longer());
             each configuration begins at --wait and keeps its own.
  --from     where the bundles are (default ../build/v2/BOARD)

A run, as in version 2: the host writes the selection words (magic, image
address, ~address, a random run number) over the probe and resets the chip
(on the Pico 2 it first switches the XIP cache on over the probe: the
switch keeps its value over the reset, see run());
the boot stub starts that image; the image writes its results, its own
address and the run number at the start of RAM (bench/main.c, struct
results, "VLC1" version 1). A run file is written only if address and run
number are the ones asked for, the image says it is done, the cycle counter
ran, and the configuration's results equal the reference's on every call
(errors 0); otherwise the run is logged as giving no file.
Every run's known-answer sets are compared at once with the expected ones
(../build/gen/kat_expected.json, read before anything is written). The first
run whose sets differ, or whose timed digests differ from the reference's,
stops the script (exit 2): it names the configuration, the placement, the pass
and the sets, and no later bundle is written. Its result block is kept: a run
with differing sets as its run file (the records tool refuses it), one with
differing timed digests as differs-<run file's name>.

An image of an AEAD configuration (a bundle whose manifest says family "aead", or "aead-long", with 64-bit sums and longer
waits; bench/main_aead.c, "VLA2") is run and
stopped the same way, with a result block and a run file of its own (schema "crypto-aead-bench-run/1") and its expected
answers in ../build/gen/kat_aead_expected.json: the vector block's SHA-256, the known-answer sets, what a refused tag
leaves in the output where the library documents it (and one thing only in every case), and the fold of each timed
operation. The image times nothing when an answer is wrong by itself.

OUTDIR gets run.log, build.json and bundle<N>.json (what was built and
flashed) and <adapter>-p<placement>-pass<P>.json for each run (schema
"crypto-bench-run/1"; the cycles are the board's time_call() counts less the
board's counter-read overhead, as in version 2; the baseline is our
reference in the same image). A new kind: its result block in decode() and NWORDS, its record() fields.
Environment: PROBE, VL_BOARD_LOCKED as run-one.py.
Exit: 0 every run gave a file, 1 not, 2 the probe or the board failed.
"""
import fcntl
import importlib.util
import json
import os
import random
import re
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
RB = os.path.normpath(os.path.join(KIND, "../../firmware/nrf5340-rb-bench"))
sys.path.insert(0, RB)
sys.path.append(HERE)
import aeadsets  # noqa: E402
_spec = importlib.util.spec_from_file_location("run_one", os.path.join(RB, "run-one.py"))
v2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v2)   # probe(), must(), lab_board(), BOARD, ProbeError, SELECT_MAGIC, RESULTS, MAX_WAIT

SCHEMA = "crypto-bench-run/1"
RESULT_MAGIC, RESULT_VERSION = 0x564C4331, 1      # "VLC1", bench/main.c
NLIBS, STAT_WORDS, NSETS = 2, 5, 5
OPS = ["one:0", "one:64", "one:1024", "one:4096", "stream:4096/64", "stream:4096/1"]   # bench/main.c OPS, in order
HEAD = 8                                          # magic, version, done, clock_hz, runs, nops, nlibs, ctx_bytes
KAT_WORDS = NSETS * 9                             # per set: cases, fold[8]
LIB_WORDS = 2 * len(OPS) * STAT_WORDS + 1         # s[cache][op], errors
NWORDS = HEAD + KAT_WORDS + NLIBS * LIB_WORDS + len(OPS) + 6   # + stack[op]; dwt_stalls, board_id, read_overhead,
                                                  # empty_call_min, image_base, nonce
CACHE = ["off", "on"]
BOARD_IDS = {1: "nRF5340 DK, application core (Cortex-M33)", 2: "NUCLEO-G0B1RE (STM32G0B1RET6, Cortex-M0+)",
             3: "NUCLEO-G474RE (STM32G474RET6, Cortex-M4F)", 4: "NUCLEO-H723ZG (STM32H723ZGT6, Cortex-M7)",
             5: "SAM D20 Xplained Pro (ATSAMD20J18A, Cortex-M0+)", 6: "Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33)"}


def stat(words, pos, overhead):
    mn, mx, total, first, count = words[pos:pos + STAT_WORDS]
    if count == 0:
        return None
    return {"min": mn - overhead, "max": mx - overhead, "mean": round(total / count - overhead, 3),
            "first": first - overhead, "count": count}


def decode(words, name):
    """The result block (NWORDS words) -> (header dict, [baseline, configuration] results). The header carries the
    board's known-answer sets (count and fold, in bench/gen-vectors.py's order; compared with kat_expected.json by
    the records tool), the context's bytes and the configuration's stack per operation (0: not measured)."""
    if len(words) != NWORDS:
        raise ValueError(f"{len(words)} words, {NWORDS} expected")
    magic, version, done, clock_hz, runs, nops, nlibs, ctx_bytes = words[:HEAD]
    if magic != RESULT_MAGIC or version != RESULT_VERSION or nlibs != NLIBS or nops != len(OPS):
        raise ValueError("header " + " ".join(f"{x:#x}" for x in words[:HEAD]))
    kat = []
    for k in range(NSETS):
        w = words[HEAD + 9 * k:HEAD + 9 * k + 9]
        kat.append({"cases": w[0], "fold": "".join(f"{x:08x}" for x in w[1:])})
    t = HEAD + KAT_WORDS + NLIBS * LIB_WORDS
    stack = dict(zip(OPS, words[t:t + len(OPS)]))
    dwt_stalls, board_id, overhead, empty_raw, image_base, nonce = words[t + len(OPS):t + len(OPS) + 6]
    libs = []
    for k, lname in enumerate(("baseline", name)):
        pos = HEAD + KAT_WORDS + k * LIB_WORDS
        res = {}
        for c, cache in enumerate(CACHE):
            for o, op in enumerate(OPS):
                res[f"{op}/cache_{cache}"] = stat(words, pos + (c * len(OPS) + o) * STAT_WORDS, overhead)
        libs.append({"name": lname, "results": res, "errors": words[pos + LIB_WORDS - 1]})
    head = {"done": done, "clock_hz": clock_hz, "runs": runs, "ctx_bytes": ctx_bytes, "kat": kat, "stack": stack,
            "dwt_stalls": dwt_stalls, "board_id": board_id, "overhead": overhead, "empty_call_raw_min": empty_raw,
            "image_base": image_base, "nonce": nonce}
    return head, libs


# the AEAD images' result block (bench/main_aead.c struct results)
AEAD_SCHEMA = "crypto-aead-bench-run/1"
AEAD_MAGIC, AEAD_VERSION = 0x564C4132, 1          # "VLA2"
AEAD_OPS = ["setup", "seal:0", "seal:64", "seal:1024", "seal:4096", "open:0", "open:64", "open:1024", "open:4096",
            "stream:4096/64", "setup256", "seal256:4096", "open256:4096"]
AEAD_BASE = ["sha256:64", "sha256:1024"]
AEAD_FIELDS = ["key_lens", "nonce_lens", "tag_lens", "buffers", "tag_check", "after_refusal", "null_len0_ok", "flags"]
AEAD_OP_WORDS = STAT_WORDS + 8
AEAD_NWORDS = 8 + len(AEAD_FIELDS) + 11 + NSETS * 9 + 1 + 2 * len(AEAD_OPS) * AEAD_OP_WORDS + 2 * len(AEAD_BASE) * STAT_WORDS \
    + len(AEAD_OPS) + 6
PRIMITIVES = {1: "chacha20-poly1305", 2: "aes-gcm", 3: "aes-ccm"}
BUFFERS = ["both", "in-place", "separate", "open-in-place"]   # the last: sealed into a second buffer, opened either way
TAG_CHECK = ["library", "library-call", "adapter"]
AFTER_REFUSAL = ["not stated", "untouched", "zeroed"]
SEEN = {1: "untouched", 2: "zeroed", 4: "plaintext", 8: "other"}


# the images built with main_aead.c's AEAD_LONG (family "aead-long", version 2): a sum's high word in each result, and at the
# end the operations not timed, a bit each, per cache
LONG_VERSION, LONG_NWORDS = 2, AEAD_NWORDS + 2 * len(AEAD_OPS) + 2 * len(AEAD_BASE) + 2
LONG_MAX_WAIT = 1700.0   # seconds: a slow library's image. With AES-GCM the slowest needs 320 to 450 on the SAM D20, and AES-CCM takes two block encryptions
# where AES-GCM takes one; on the Pico 2, whose waits are 30, 60 and so on, the last step below this is 1,620


def longer(w, long_image):
    """the wait after one of w seconds that was too short: twice as long; for a slow library's image from 320 on half as long again"""
    return w * (1.5 if long_image and w >= 320 else 2)


def aead(man):
    return man.get("family", "sha256").startswith("aead")


def nwords(man):
    return {"aead": AEAD_NWORDS, "aead-long": LONG_NWORDS}.get(man.get("family"), NWORDS)


def hexwords(w):
    return "".join(f"{x:08x}" for x in w)


def decode_aead(words):
    """An AEAD image's result block (AEAD_NWORDS words) -> (header dict, [per cache, per operation: result or None], in
    order, [per cache, per baseline length: result])."""
    if len(words) not in (AEAD_NWORDS, LONG_NWORDS):
        raise ValueError(f"{len(words)} words, {AEAD_NWORDS} or {LONG_NWORDS} expected")
    long = len(words) == LONG_NWORDS
    pos = 0

    def take(n):
        nonlocal pos
        pos += n
        return words[pos - n:pos]

    def take_stat():
        s = take(STAT_WORDS)
        return s[:2] + [s[2] + (take(1)[0] << 32)] + s[3:] if long else s
    magic, version, done, clock_hz, nops, primitive, ctx_bytes, stream_bytes = take(8)
    if magic != AEAD_MAGIC or version != (LONG_VERSION if long else AEAD_VERSION) or nops != len(AEAD_OPS):
        raise ValueError("header " + " ".join(f"{x:#x}" for x in words[:8]))
    fields = dict(zip(AEAD_FIELDS, take(len(AEAD_FIELDS))))
    found, = take(1)
    vectors = hexwords(take(8))
    refused, kat_bad = take(2)
    kat = []
    for _ in range(NSETS):
        w = take(9)
        kat.append({"cases": w[0], "fold": hexwords(w[1:])})
    first_setup, = take(1)
    t = len(words) - (8 if long else 6)
    overhead = words[t + 2]
    ops, base = [], []
    for _ in range(2 * len(AEAD_OPS)):
        s, fold = stat(take_stat(), 0, overhead), hexwords(take(8))
        ops.append(dict(s, fold=fold) if s else None)
    for _ in range(2 * len(AEAD_BASE)):
        base.append(stat(take_stat(), 0, overhead))
    stack = dict(zip(AEAD_OPS, take(len(AEAD_OPS))))
    dwt_stalls, board_id, overhead, empty_raw, image_base, nonce = take(6)
    left = [f"{op}/cache_{c}" for c, m in zip(CACHE, take(2)) for i, op in enumerate(AEAD_OPS) if m >> i & 1] if long else []
    head = {"done": done, "clock_hz": clock_hz, "version": version, "not_timed": left, "primitive": PRIMITIVES.get(primitive, str(primitive)), "ctx_bytes": ctx_bytes,
            "stream_bytes": stream_bytes, "fields": fields, "block_found": found, "vectors_sha256": vectors, "refused": refused,
            "kat_bad": kat_bad, "kat": kat, "first_setup": first_setup - overhead if first_setup else None, "stack": stack,
            "dwt_stalls": dwt_stalls, "board_id": board_id, "overhead": overhead, "empty_call_raw_min": empty_raw,
            "image_base": image_base, "nonce": nonce}
    return head, ops, base


def key_lens(f):
    """the key lengths, in bytes, of an image's fields"""
    return [8 * i for i in (2, 3, 4) if f["key_lens"] >> i & 1]


def tag_lens(f):
    return [i for i in range(1, 17) if f["tag_lens"] >> i & 1]


def nonce_lens(f):
    return [i for i in range(1, 32) if f["nonce_lens"] >> i & 1] + (["longer"] if f["nonce_lens"] & 1 else [])


COUNTER_24 = ("samd20", "stm32g0b1")   # the Cortex-M0+ boards time with the 24-bit SysTick, the others with DWT's 32 bits


def differs_aead(head, ops, exp, board="samd20"):
    """What of an AEAD run's answers is not as expected, in words ("": nothing); exp: kat_aead_expected.json"""
    e = next((p for p in exp["primitives"] if p["primitive"] == head["primitive"]), None)
    if e is None:
        return f"NO EXPECTED ANSWERS for the primitive {head['primitive']}"
    if not head["block_found"] or head["vectors_sha256"] != e["vectors_sha256"]:
        return "THE VECTOR BLOCK is not on the board, or not the one built (nothing is said of the library)"
    f, why = head["fields"], []
    bad = []
    owed = aeadsets.sets(e, key_lens(f), nonce_lens(f), tag_lens(f))
    timed = aeadsets.timed(e, key_lens(f), head["ctx_bytes"], head["stream_bytes"])
    for i, (x, k) in enumerate(zip(owed, head["kat"])):
        none = (i == 2 and f["buffers"] != 0) or (i == 3 and not head["stream_bytes"])
        if k["cases"] != (0 if none else x["vectors"]) or (not none and k["fold"] != x["fold"]):
            bad.append(x["name"])
    if bad:
        why.append(f"KNOWN ANSWERS DIFFER: {', '.join(bad)}")
    if head["kat_bad"]:
        why.append(f"{head['kat_bad']} ANSWERS WRONG BY THEMSELVES, nothing timed")
    seen = [n for b, n in SEEN.items() if head["refused"] & b]
    if len(seen) != 1:
        why.append(f"AFTER A REFUSED TAG the output is {' and '.join(seen) or 'of no kind'}")
    elif f["after_refusal"] and seen[0] != AFTER_REFUSAL[f["after_refusal"]]:
        why.append(f"AFTER A REFUSED TAG the output is {seen[0]}, documented {AFTER_REFUSAL[f['after_refusal']]}")
    if not head["kat_bad"]:
        off = []
        for i, got in enumerate(ops):
            op, cache = AEAD_OPS[i % len(AEAD_OPS)], CACHE[i // len(AEAD_OPS)]
            x = timed.get(op)
            want = x is not None and f"{op}/cache_{cache}" not in head["not_timed"]
            if (got is not None) != want or (want and (got["count"], got["fold"]) not in aeadsets.folds(x, head["version"])):
                off.append(f"{op}/cache_{cache}")
            if board in COUNTER_24 and got and abs(got["max"] - got["min"] - 2 ** 24) < 2 ** 20:
                why.append(f"A WRAP OF THE 24-BIT COUNTER lost or counted twice: {op}/cache_{cache}, {got['min']} to {got['max']} cycles")
        if off:
            why.append(f"TIMED ANSWERS DIFFER: {', '.join(off)}")
    return "; ".join(why)


class AnswersDiffer(Exception):
    """A run's digests are not the expected ones: a possible defect (RUNBOOK 5.3), never tried again here."""


def differs(rec, exp):
    """What of a run's digests is not as expected, in words ("": nothing): its known-answer sets against exp
    (kat_expected.json's sets, in order; count and fold), its timed digests against the reference's."""
    bad = [x["name"] for x, k in zip(exp, rec["kat"]) if (k["cases"], k["fold"]) != (x["vectors"], x["fold"])]
    if len(rec["kat"]) != len(exp):
        bad.append(f"{len(rec['kat'])} sets instead of {len(exp)}")
    why = [f"KNOWN ANSWERS DIFFER: {', '.join(bad)}"] if bad else []
    ref, own = (lib["errors"] for lib in rec["libs"])
    if ref or own:
        why.append(f"TIMED DIGESTS DIFFER from the reference's: {own} calls, the reference's own {ref}")
    return "; ".join(why)


def read_words(out):
    return [int(x, 16) for x in re.sub(r"^[0-9a-fA-F]{8}:", "", out, flags=re.M).split() if re.fullmatch(r"[0-9a-fA-F]{8}", x)]


def main():
    args = sys.argv[1:]
    if args[:1] == ["decode"] and len(args) == 5:
        man = json.load(open(args[2]))
        im = next(i for i in man["images"] if i["adapter"] == args[3] and i["place"] == int(args[4]))
        head, libs = decode([int(w, 16) for w in open(args[1]).read().split()], im["name"])
        print(json.dumps({"head": head, "libs": libs}, indent=1))
        return 0
    if len(args) < 2 or args[0] not in v2.BOARD or args[1].startswith("-"):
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
        bundles = sorted(int(m.group(1)) for m in (re.fullmatch(r"bundle(\d+)\.json", f) for f in os.listdir(src)) if m)
    mans = [json.load(open(os.path.join(src, f"bundle{n}.json"))) for n in bundles]
    built = json.load(open(os.path.join(src, "build.json")))
    if not mans or any(m["board"] != board or m.get("kind") != "crypto" for m in mans) or built["board"] != board:
        sys.exit(f"{src}: no crypto bundles of {board}")
    for m in mans:
        n = 4 * nwords(m)
        if m["result_bytes"] != n:
            sys.exit(f"{src}: the images' result block is not the {n} bytes this script reads")
    exp = {"sha256": json.load(open(os.path.join(KIND, "build", "gen", "kat_expected.json")))["sets"]}
    if any(aead(m) for m in mans):
        exp["aead"] = exp["aead-long"] = json.load(open(os.path.join(KIND, "build", "gen", "kat_aead_expected.json")))
    if board == "samd20":   # OpenOCD stand-in for probe-rs, as run-one.py
        os.environ["PATH"] = os.path.join(RB, "../common/samd20/bin") + os.pathsep + os.environ["PATH"]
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
    state = {"wait": wait, "waits": {}, "bad": 0, "runs": 0, "writes": 0}
    say(f"{board}: crypto bundles {bundles} from {src} ({built['bench_commit']}), {passes} passes, {probe_rs}")
    try:
        for man in mans:
            images = [im for im in man["images"] if adapters is None or im["adapter"] in adapters]
            images = images[:only] if only else images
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
                if board == "rp2350" and man["flash_pages_written"] > PART_UNITS:
                    write_parts(elf, pr, outdir, name, say)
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
            with open(os.path.join(outdir, f"bundle{man['bundle']}.json"), "w") as fh:
                json.dump(man, fh, indent=1)
            for p in range(1, passes + 1):
                for im in (images if p % 2 else images[::-1]):
                    run(board, pr, man, built, im, p, outdir, state, say, probe_rs, exp[man.get("family", "sha256")])
    except (v2.ProbeError, AnswersDiffer) as e:
        say(f"STOPPED: {e}")
        say(f"{state['runs']} runs, {state['bad']} without a file, {state['writes']} flash writes")
        return 2
    say(f"done: {state['runs']} runs, {state['bad']} without a file, {state['writes']} flash writes, wait {state['wait']:g} s")
    return 1 if state["bad"] else 0


def run(board, pr, man, built, im, p, outdir, state, say, probe_rs, exp):
    sel, base = int(man["select_addr"], 16), int(im["base"], 16)
    res_addr = int(man["results_addr"], 16)
    what = f"{im['adapter']} p{im['place']} {im['base']}"
    state["runs"] += 1
    rec, attempt, failures = None, 0, 0
    waits = state["waits"]
    is_aead, limit = aead(man), LONG_MAX_WAIT if man.get("family") == "aead-long" else v2.MAX_WAIT
    while rec is None and failures < 3 and waits.get(im["adapter"], state["wait"]) <= limit:
        attempt += 1
        w = waits.get(im["adapter"], state["wait"])
        nonce = random.getrandbits(32)
        t0 = time.time()
        v2.must(["write"] + pr + ["b32", f"{sel:#x}", f"{v2.SELECT_MAGIC:#x}", f"{base:#x}", f"{~base & 0xFFFFFFFF:#x}", f"{nonce:#x}"],
                f"{what}: selection", limit=30, tries=3)
        # "not finished" (done and clock_hz), after the selection, as run-one.py (the STM32H7 note there)
        v2.must(["write"] + pr + ["b32", f"{res_addr + 8:#x}", "0", "0"], f"{what}: clearing the results", limit=30, tries=3)
        if board == "rp2350":
            # XIP_CTRL keeps its value over this reset, and an image looked at before it had finished may
            # have left the XIP cache off (main.c measures with it off, then on): the next start would run
            # with it off until its first board_cache() (start-up about 50 times slower, empty call 275
            # cycles instead of 5). Every start gets the state a finished run leaves: the cache on.
            v2.must(["write"] + pr + ["b32", XIP_CTRL_SET, XIP_CTRL_EN], f"{what}: XIP cache on", limit=30, tries=3)
            v2.probe(["write"] + pr + ["b32", "0xE000ED0C", "0x05FA0004"], limit=20)
        else:
            v2.must(["reset"] + pr, f"{what}: reset", limit=60, tries=3)
        time.sleep(w)
        rc, out = v2.probe(["read"] + pr + ["b32", f"{res_addr:#x}", str(nwords(man))], limit=60)
        words = read_words(out) if rc == 0 else []
        took = time.time() - t0
        try:
            head, *libs = decode_aead(words) if is_aead else decode(words, im["name"])
        except ValueError as e:
            why, failures = str(e), failures + 1
        else:
            if head["done"] != 1:
                why, waits[im["adapter"]] = "not finished", longer(w, limit == LONG_MAX_WAIT)
            elif head["image_base"] != base or head["nonce"] != nonce:
                why, failures = f"not this start: image {head['image_base']:#x}, run number {head['nonce']:#x}", failures + 1
            else:
                rec = (record_aead if is_aead else record)(board, head, *libs, im, man, built, nonce, took, w, attempt, p, probe_rs)
                waits[im["adapter"]] = w   # its own: a slow configuration's wait is not the next one's
                break
        say(f"{what}: {why} after {w:g} s (attempt {attempt})")
    name = f"{im['adapter']}-p{im['place']}-pass{p}.json"
    why = "" if not rec else differs_aead(head, libs[0], exp, board) if is_aead else differs(rec, exp)
    if why:
        if rec.get("invalid"):
            state["bad"], name = state["bad"] + 1, "differs-" + name
        with open(os.path.join(outdir, name), "w") as fh:
            json.dump(rec, fh, indent=1)
        raise AnswersDiffer(f"{what} pass {p} ({rec['name']}): {why} ({name})")
    if rec is None or rec.get("invalid"):
        state["bad"] += 1
        say(f"{what} pass {p}: NO RUN FILE" + (f" ({rec['invalid']})" if rec else ""))
        return
    with open(os.path.join(outdir, name), "w") as fh:
        json.dump(rec, fh, indent=1)
    if is_aead:
        s, o = (rec["results"].get(f"{k}:4096/cache_on", {"mean": "not timed"}) for k in ("seal", "open"))
        say(f"{what} pass {p}: seal and open 4096 cache on: {s['mean']} and {o['mean']} cycles, known-answer sets "
            f"{sum(1 for k in rec['kat'] if k['cases'])}, after a refused tag {rec['refused_output']}, {took:.1f} s")
        return
    key = "one:4096/cache_on"
    s, b = rec["libs"][1]["results"][key], rec["libs"][0]["results"][key]
    say(f"{what} pass {p}: one:4096 cache on: {s['mean'] if s else 'none'} cycles, reference {b['mean'] if b else 'none'}, "
        f"known-answer sets {sum(1 for k in rec['kat'] if k['cases'])}, errors {rec['libs'][1]['errors']}, {took:.1f} s")


# The Pico 2 in this lab: while the probe writes flash, the board's own USB
# port cannot answer its host, and about 65 s after the write starts the
# host's hub power-cycles that port, so a long write loses the board's
# power. A part of at most PART_UNITS units of 4096 bytes takes 25 to 30 s.
XIP_CTRL_SET, XIP_CTRL_EN = "0x400CA000", "0x3"   # RP2350: XIP_CTRL (0x400C8000) through its set alias; EN_SECURE | EN_NONSECURE
PART_UNITS = 250
PART_SPACING = 70   # seconds from the start of a part before the next: past that power cycle, if one comes


def write_parts(elf, pr, outdir, name, say):
    """Write the loadable segments of elf in parts of whole segments, each
    at most PART_UNITS units, as Intel HEX files; wait between parts until
    the board answers again. The caller compares the whole bundle after."""
    d = open(elf, "rb").read()
    phoff, = struct.unpack_from("<I", d, 28)
    phentsize, phnum = struct.unpack_from("<HH", d, 42)
    segs = sorted((pa, d[off:off + fsz]) for t, off, va, pa, fsz, msz in
                  (struct.unpack_from("<IIIIII", d, phoff + i * phentsize) for i in range(phnum)) if t == 1 and fsz)

    def units(part):
        return sum(-(-len(b) // 4096) for _, b in part)
    parts, cur = [], []
    for seg in segs:
        if units([seg]) > PART_UNITS:
            raise v2.ProbeError(f"{name}: a segment at {seg[0]:#x} is larger than a part ({PART_UNITS} units)")
        if cur and units(cur + [seg]) > PART_UNITS:
            parts.append(cur)
            cur = []
        cur.append(seg)
    parts.append(cur)

    def rec(kind, addr, data):
        b = bytes([len(data), addr >> 8 & 255, addr & 255, kind]) + data
        return ":" + (b + bytes([-sum(b) & 255])).hex().upper() + "\n"
    say(f"{name}: {units(segs)} units in {len(parts)} parts of at most {PART_UNITS}")
    for n, part in enumerate(parts):
        hexfile = os.path.join(outdir, f"{os.path.basename(elf)}.part{n}.hex")
        with open(hexfile, "w") as fh:
            for pa, b in part:
                hi = None
                for k in range(0, len(b), 32):
                    a = pa + k
                    if a >> 16 != hi:
                        hi = a >> 16
                        fh.write(rec(4, 0, struct.pack(">H", hi)))
                    fh.write(rec(0, a & 0xFFFF, b[k:k + 32]))
            fh.write(":00000001FF\n")
        for _ in range(24):   # the board must answer before a part starts (at most 2 minutes)
            if v2.probe(["read"] + pr + ["b32", f"{segs[0][0]:#x}", "1"], limit=30)[0] == 0:
                break
            time.sleep(5)
        else:
            raise v2.ProbeError(f"{name} part {n}: the board does not answer")
        t0 = time.time()
        out = v2.download("rp2350", pr, hexfile, f"{name} part {n}", ["--preverify", "--binary-format", "hex"], f"{name} part {n}: flash write",
                      limit=300)
        say(f"{name} part {n}: {units(part)} units {part[0][0]:#x}..{part[-1][0] + len(part[-1][1]):#x}, "
            f"{time.time() - t0:.0f} s: {(out.strip().splitlines() or [''])[-1]}")
        os.remove(hexfile)
        time.sleep(max(0.0, PART_SPACING - (time.time() - t0)))
    for _ in range(24):
        if v2.probe(["read"] + pr + ["b32", f"{segs[0][0]:#x}", "1"], limit=30)[0] == 0:
            return
        time.sleep(5)
    raise v2.ProbeError(f"{name}: the board does not answer after the last part")


def record_aead(board, head, ops, base, im, man, built, nonce, took, wait, attempt, p, probe_rs):
    """an AEAD image's run file: record()'s fields but for SHA-256's own, and the AEAD's"""
    rec = record(board, dict(head, runs=None), [{"errors": 0}, {"errors": 0}], im, man, built, nonce, took, wait, attempt, p, probe_rs)
    for k in ("libs", "runs"):
        del rec[k]
    f = head["fields"]
    names = [f"{op}/cache_{c}" for c in CACHE for op in AEAD_OPS]
    rec.update(schema=AEAD_SCHEMA, result_version=head["version"], primitive=head["primitive"],
               ops=[op for op in AEAD_OPS if any(ops[i] for i in range(len(ops)) if AEAD_OPS[i % len(AEAD_OPS)] == op)],
               key_lens=key_lens(f), nonce_len=13 if head["primitive"] == "aes-ccm" else 12,
               nonce_lens=nonce_lens(f),
               tag_len=16, tag_lens=tag_lens(f), aad_len=12, stream_bytes=head["stream_bytes"],
               key_setup=head["ctx_bytes"] > 0, buffers=BUFFERS[f["buffers"]], tag_check=TAG_CHECK[f["tag_check"]], after_refusal=AFTER_REFUSAL[f["after_refusal"]],
               refused_output=[n for b, n in SEEN.items() if head["refused"] & b], vectors_sha256=head["vectors_sha256"],
               first_setup=head["first_setup"], results={n: r for n, r in zip(names, ops) if r},
               baseline={f"{b}/cache_{c}": r for (c, b), r in zip(((c, b) for c in CACHE for b in AEAD_BASE), base) if r})
    if head["version"] == LONG_VERSION:   # a call would be longer than the 32 bits a count of cycles has
        rec["not_timed"] = head["not_timed"]
    rec["stack"] = {op: v for op, v in head["stack"].items() if op in rec["ops"]}
    return rec


def record(board, head, libs, im, man, built, nonce, took, wait, attempt, p, probe_rs):
    rec = {"schema": SCHEMA, "result_version": RESULT_VERSION, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "host": os.uname().nodename, "board": v2.BOARD[board][1], "core": v2.BOARD[board][2], "board_id": head["board_id"],
           "board_decoded": BOARD_IDS.get(head["board_id"], str(head["board_id"])), "code_location": "flash",
           "kind": "crypto", "bench_commit": built["bench_commit"], "toolchain_image": built["toolchain_image"],
           "adapter": im["adapter"], "lang": im.get("kind"), "name": im["name"], "place": im["place"],
           "slot": {k: im[k] for k in ("segment", "offset", "slot_bytes") if k in im},
           "image_base": f"{head['image_base']:#010x}", "image_bytes": im["bytes"], "fw_sha256": im["sha256"],
           "image_sha256": im["image_sha256"], "sizes": im.get("sizes"), "fixed_sha256": man["fixed_sha256"],
           "boot_image_sha256": man["boot_image_sha256"], "bundle": man.get("bundle"), "bundle_sha256": man["bundle_sha256"],
           "far_bytes": man.get("far_bytes", 0), "layout": man.get("layout"), "run_number": f"{nonce:#010x}", "pass": p, "attempt": attempt,
           "wait_s": wait, "seconds": round(took, 2), "probe_rs": probe_rs, "clock_hz": head["clock_hz"],
           "runs": head["runs"], "ops": OPS, "ctx_bytes": head["ctx_bytes"], "kat": head["kat"], "stack": head["stack"],
           "overhead_subtracted": head["overhead"], "empty_call_raw_min": head["empty_call_raw_min"], "libs": libs}
    # data of the library that stayed on its own boundary while the code followed the placement (onecrypto.py check():
    # how far off, and the boundary); an image without any says nothing
    rec.update({k: im[k] for k in ("data_slack", "data_align") if im.get(k)})
    if head["dwt_stalls"]:
        rec["invalid"] = f"cycle counter stalled ({head['dwt_stalls']:#x})"
    elif libs[1]["errors"] or libs[0]["errors"]:
        rec["invalid"] = f"results differ from the reference ({libs[1]['errors']} calls; baseline {libs[0]['errors']})"
    return rec


if __name__ == "__main__":
    sys.exit(main())
