#!/usr/bin/env python3
"""The result block of the timers kind's one-context image (onemain.c, struct results, "VLTC" version 1 or 2): its
layout, decode() for the runner (run-cost.py) and encode() for the runner's test without a board
(test_costrunner.py). Kept beside onemain.c: a change of the struct is a change here, and onetimer.py checks the
block's size in every image against RESULT_WORDS (the same number, words()).
"""
RESULT_MAGIC, RESULT_VERSION = 0x564C5443, 1     # "VLTC"; version 2 (the Pico 2 from tools-v1.21.51): calls_per_case
NS = (1, 10, 100)                                # onemain.c NS
OPS = ("start_first", "start_middle", "start_last", "stop_first", "stop_middle", "stop_last",
       "expire_nothing_due", "expire_one_due", "poll_nothing_due", "poll_one_due")   # onemain.c, in order
CACHE = ("off", "on")
NN, NOP, NLIBS, STAT_WORDS = len(NS), len(OPS), 2, 5
HEAD = 12                                        # magic .. n_count
LIB_WORDS = 2 * NN * NOP * STAT_WORDS + 2 + 2    # s[cache][N][op], errors[2], first_error, first_case
TAIL = 6                                         # dwt_stalls, board_id, read_overhead, empty_call_min, image_base, nonce
SMOKE_MODE = 0x53
FAULTS = ("ok", "an alarm fired twice", "an alarm never fired", "an alarm fired early", "out of order",
          "fired although stop said removed", "stop said not pending, it never fired", "interrupts left off",
          "a crash", "a start refused", "a call did not return")   # ../trial.h FAULT


def words():
    return HEAD + NLIBS * LIB_WORDS + TAIL


def stat(w, pos, overhead):
    mn, mx, total, first, count = w[pos:pos + STAT_WORDS]
    if count == 0:
        return None
    return {"min": mn - overhead, "max": mx - overhead, "mean": round(total / count - overhead, 3),
            "first": first - overhead, "count": count}


def calls_per_case(version, runs):
    """the timed calls of a case per cache state, from the version word and runs: version 1 the same with the cache off
    and on; version 2 (onemain.c OFF_CALLS) with the cache off the number in the word's high half"""
    if version == RESULT_VERSION:
        return {"off": runs, "on": runs}
    if version & 0xffff == 2 and version >> 16:
        return {"off": version >> 16, "on": runs}
    return None


def key(cache, n, op):
    return f"{op}/n{n}/cache_{cache}"


def decode(w, name):
    """The result block (words() words) -> (header dict, [baseline, configuration])."""
    if len(w) != words():
        raise ValueError(f"{len(w)} words, {words()} expected")
    magic, version, done, clock_hz, runs, nn, ops, nlibs, width, periodic, has, n_count = w[:HEAD]
    calls = calls_per_case(version, runs)
    if magic != RESULT_MAGIC or calls is None or (nn, ops, nlibs) != (NN, NOP, NLIBS) or not 1 <= n_count <= NN:
        raise ValueError("header " + " ".join(f"{x:#x}" for x in w[:HEAD]))
    t = HEAD + NLIBS * LIB_WORDS
    dwt_stalls, board_id, overhead, empty_raw, image_base, nonce = w[t:t + TAIL]
    libs = []
    for k, lname in enumerate(("baseline", name)):
        pos = HEAD + k * LIB_WORDS
        res = {}
        for c, cache in enumerate(CACHE):
            for ni, n in enumerate(NS):
                for oi, op in enumerate(OPS):
                    s = stat(w, pos + ((c * NN + ni) * NOP + oi) * STAT_WORDS, overhead)
                    if s:
                        res[key(cache, n, op)] = s
        e = pos + 2 * NN * NOP * STAT_WORDS
        errors = w[e] + w[e + 1]
        lib = {"name": lname, "results": res, "errors": errors, "errors_by_cache": {"off": w[e], "on": w[e + 1]}}
        if errors:
            fc = w[e + 3]
            lib["first_error"] = {"fault": FAULTS[w[e + 2]] if w[e + 2] < len(FAULTS) else str(w[e + 2]),
                                  "cache": CACHE[fc >> 16 & 1], "n": NS[fc >> 8 & 0xFF] if (fc >> 8 & 0xFF) < NN else None,
                                  "op": OPS[fc & 0xFF] if (fc & 0xFF) < NOP else None}
        libs.append(lib)
    head = {"done": done, "clock_hz": clock_hz, "calls_per_case": calls, "result_version": version & 0xffff, "width": width, "periodic": periodic,
            "ops": [op for k, op in enumerate(OPS) if has >> k & 1], "n_count": n_count, "ns": list(NS[:n_count]),
            "mode": "smoke" if n_count == 1 and nonce & 0xFF == SMOKE_MODE else "series",
            "dwt_stalls": dwt_stalls, "board_id": board_id, "overhead": overhead, "empty_call_raw_min": empty_raw,
            "image_base": image_base, "nonce": nonce}
    return head, libs


def encode(done=1, clock_hz=170000000, runs=256, n_count=3, width=32, periodic=0, has=0b0000111111, board_id=3,
           overhead=1, empty_raw=6, image_base=0, nonce=0, errors=(0, 0), cycles=100, dwt_stalls=0, off_calls=None):
    """A result block as an image would write it: every operation of has at the first n_count N, for both libs,
    min = max = first = cycles + overhead and the sum to match; errors (baseline, configuration) in cache off;
    off_calls: a version 2 block with that many calls per case in cache off."""
    w = [RESULT_MAGIC, 2 | off_calls << 16 if off_calls else RESULT_VERSION, done, clock_hz, runs, NN, NOP, NLIBS, width, periodic, has, n_count]
    for k in range(NLIBS):
        lib = [0] * LIB_WORDS
        for c in range(2):
            for ni in range(n_count):
                for oi in range(NOP):
                    if has >> oi & 1:
                        p = ((c * NN + ni) * NOP + oi) * STAT_WORDS
                        v, r = cycles + overhead, off_calls if off_calls and not c else runs
                        lib[p:p + STAT_WORDS] = [v, v, v * r, v, r]
        e = 2 * NN * NOP * STAT_WORDS
        lib[e] = errors[k]
        if errors[k]:
            lib[e + 2], lib[e + 3] = 2, 0
        w += lib
    w += [dwt_stalls, board_id, overhead, empty_raw, image_base, nonce]
    return w
