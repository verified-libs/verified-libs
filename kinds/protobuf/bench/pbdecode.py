"""Decode the Protocol Buffers kind's result block (pbmain.c struct results, RESULT_VERSION 1: 385 words) into a dict.

Usage: python3 -I pbdecode.py WORDS_FILE   (one hex word per line, as the board or the host run gives them) -> JSON
As a module: decode(words) -> dict.
"""
import json
import sys

MAGIC, VERSION, WORDS = 0x564C5042, 1, 385
NMSG, NOPS = 7, 2
MSGS = ["reading", "config", "nested", "choice", "table", "reading2", "config2"]
OPS = ["encode", "decode"]
HDR = ["magic", "version", "done", "clock_hz", "runs", "msgs", "supported", "nlibs",
       "n_valid", "n_accept", "n_malformed", "n_capacity", "n_guards"]
STAT = ["min", "max", "sum", "first", "count"]
BITS = [("valid_dec", 2), ("valid_enc", 2), ("accept", 1), ("malformed", 3), ("capacity", 1)]
LIBRES = 2 * NMSG * NOPS * len(STAT) + 2 + 1 + NMSG + NMSG * NOPS + sum(n for _, n in BITS) + 1 + 2   # 176
TAIL = ["dwt_stalls", "board_id", "read_overhead", "empty_call_min", "image_base", "nonce"]


def bits(words, n):
    """The case indices whose bit is set, of the first n."""
    return [i for i in range(n) if words[i // 32] >> (i % 32) & 1]


def decode(w):
    if len(w) != WORDS:
        raise ValueError(f"{len(w)} words, not {WORDS}")
    h = dict(zip(HDR, w[:len(HDR)]))
    if h["magic"] != MAGIC or h["version"] != VERSION:
        raise ValueError(f"magic {h['magic']:#x} version {h['version']}")
    n = {"valid_dec": h["n_valid"], "valid_enc": h["n_valid"], "accept": h["n_accept"],
         "malformed": h["n_malformed"], "capacity": h["n_capacity"]}
    pos, libs = len(HDR), []
    for _ in range(2):
        r = w[pos:pos + LIBRES]
        pos += LIBRES
        k = 0
        cyc = {}
        for cache in range(2):
            for m in range(NMSG):
                for op in range(NOPS):
                    s = dict(zip(STAT, r[k:k + 5]))
                    k += 5
                    if s["count"]:
                        cyc[f"{['off', 'on'][cache]}/{MSGS[m]}/{OPS[op]}"] = s
        lib = {"cycles": cyc, "timed_err": r[k:k + 2], "first_err": r[k + 2]}
        k += 3
        lib["enc_len"] = dict(zip(MSGS, r[k:k + NMSG]))
        k += NMSG
        lib["stack"] = {f"{MSGS[m]}/{OPS[op]}": r[k + m * NOPS + op] for m in range(NMSG) for op in range(NOPS)}
        k += NMSG * NOPS
        for name, nw in BITS:
            lib[name] = bits(r[k:k + nw], n[name])
            k += nw
        lib["readcheck"], lib["guard_broken"], lib["guard_first"] = r[k], r[k + 1], r[k + 2]
        libs.append(lib)
    null = {f"{MSGS[m]}/{OPS[op]}": w[pos + m * NOPS + op] for m in range(NMSG) for op in range(NOPS)}
    pos += NMSG * NOPS
    out = dict(h)
    out.update(dict(zip(TAIL, w[pos:pos + len(TAIL)])))
    out["reference"], out["configuration"], out["null_stack"] = libs[0], libs[1], null
    return out


SMOKE_MODE = 0x53   # pbmain.c: the run number's low byte for a smoke
RUNS, RUNS_SMOKE = 256, 16


def mode(d):
    """The mode a decoded block ran: smoke or series (pbmain.c main: runs and msgs)."""
    if d["runs"] == RUNS_SMOKE and d["msgs"] == 0b11:
        return "smoke"
    if d["runs"] == RUNS and d["msgs"] == (1 << NMSG) - 1:
        return "series"
    return f"unknown (runs {d['runs']}, msgs {d['msgs']:#x})"


def patch(words, **f):
    """A copy of a result block with header or tail fields, or ref_timed_err / timed_err (pairs), set (the no-board
    tests)."""
    w = list(words)
    tail = len(HDR) + 2 * LIBRES + NMSG * NOPS
    for k, v in f.items():
        if k in HDR:
            w[HDR.index(k)] = v
        elif k in TAIL:
            w[tail + TAIL.index(k)] = v
        elif k in ("ref_timed_err", "timed_err"):
            o = len(HDR) + (0 if k == "ref_timed_err" else LIBRES) + 2 * NMSG * NOPS * len(STAT)
            w[o:o + 2] = list(v)
        elif k in ("readcheck", "guard_broken", "guard_first"):   # the configuration's
            o = len(HDR) + LIBRES + LIBRES - 3 + ("readcheck", "guard_broken", "guard_first").index(k)
            w[o] = v
        else:
            raise KeyError(k)
    return w


if __name__ == "__main__":
    words = [int(x, 16) for x in open(sys.argv[1]).read().split()]
    json.dump(decode(words), sys.stdout, indent=1)
    print()
