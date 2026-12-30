#!/usr/bin/env python3
"""Decode the result block of a timers concurrency image (main.c struct
results) and judge it by the classes of S1 and S2 (../contract.c TARGETS,
written into the image as s1_class and s2_class), as kinds/pools-isr/decode.py
does for the pools. The layout is read from main.c and the fault codes from
../trial.h, so that the three cannot drift apart.
Usage: python3 -I decode.py WORDS-FILE ADAPTER   (the words in hex, as probe-rs prints them)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = os.path.dirname(HERE)
MAGIC = 0x564C5431   # "VLT1"
CLASSES = ("within", "ours", "control", "outside", "na")   # main.c S1_CLASS / S2_CLASS: 0 .. 4
SCEN = ("S1", "S2")
CACHE = ("off", "on")


def layout():
    """(fault texts, the fields of struct scen_res, of struct results) from trial.h and main.c"""
    t = open(os.path.join(KIND, "trial.h")).read()
    enum = re.search(r"enum fault \{(.*?)\};", t, re.S).group(1)
    codes = [c.strip() for c in enum.replace("\n", " ").split(",") if c.strip()]
    if codes[-1] != "NF":
        sys.exit("trial.h: enum fault does not end with NF")
    body = re.search(r"static const char \*FAULT\[\] = \{(.*?)\};", t, re.S).group(1)
    texts = re.findall(r'"(.*?)"', body)
    if len(texts) != len(codes) - 1:
        sys.exit(f"trial.h: {len(texts)} fault texts for {len(codes) - 1} codes")
    m = open(os.path.join(HERE, "main.c")).read()
    cov = int(re.search(r"#define COV_WORDS (\d+)u", m).group(1))

    def fields(struct):
        b = re.search(r"struct " + struct + r" \{(.*?)\};", m, re.S).group(1)
        out = []
        for ln in b.splitlines():
            ln = ln.split("/*")[0].strip()
            if not ln:
                continue
            mm = re.match(r"(uint32_t|struct scen_res)\s+(.*);$", ln)
            if not mm:
                sys.exit(f"main.c struct {struct}: cannot read {ln!r}")
            for f in mm.group(2).split(","):
                f = f.strip()
                dims = re.findall(r"\[(\w+)\]", f)
                name = f.split("[")[0]
                n = 1
                for d in dims:
                    n *= {"NF": len(codes) - 1, "COV_WORDS": cov}.get(d) or int(d)
                out.append((name, n, mm.group(1)))
        return out
    return texts, fields("scen_res"), fields("results")


def words_needed():
    _, sr, rs = layout()
    per = sum(n for _, n, _ in sr)
    return sum(n * (per if t == "struct scen_res" else 1) for _, n, t in rs)


def head_words():
    """the words before r[][] (the head the runner watches) and the size of one struct scen_res"""
    _, sr, rs = layout()
    head = 0
    for name, n, t in rs:
        if t == "struct scen_res":
            break
        head += n
    return head, sum(n for _, n, _ in sr)


OPS = {1: "expire", 2: "start", 3: "stop"}   # trial.h enum op
NS = (1, 10, 100)                            # main.c NS


def swept(version, n_max):
    """what was swept per cache state, from the block's version word and n_max (main.c RESULT_VERSION): the numbers of
    pending alarms, and the step between the places tried (1: an interrupt at every cycle). Version 1: the same with
    the cache off and on. Version 2 (the Raspberry Pi Pico 2 from tools-v1.21.51): with the cache off 1 pending alarm
    and the step in the word's high half."""
    if version == 1:
        off, step = n_max, 1
    elif version & 0xffff == 2 and version >> 16 > 1:
        off, step = 1, version >> 16
    else:
        raise ValueError(f"result version {version:#x}, not 1 or 2 with a step")
    return {"off": {"n": [n for n in NS if n <= off], "step": step}, "on": {"n": [n for n in NS if n <= n_max], "step": 1}}


def decode(words, adapter):
    texts, sr, rs = layout()
    per = sum(n for _, n, _ in sr)
    out, i = {}, 0
    for name, n, t in rs:
        if t == "struct scen_res":
            blocks = []
            for k in range(n):
                c, j = {}, i
                for fn, fnn, _ in sr:
                    c[fn] = words[j] if fnn == 1 else list(words[j:j + fnn])
                    j += fnn
                c["faults"] = {texts[q]: v for q, v in enumerate(c["faults"]) if v}
                if c["first_fault"]:
                    cs = c["first_case"]
                    c["first"] = {"fault": texts[c["first_fault"]], "n_index": cs >> 16, "main": OPS.get(cs >> 12 & 0xf),
                                  "where": cs >> 8 & 0xf, "interrupt": OPS.get(cs >> 4 & 0xf), "iwhere": cs & 0xf,
                                  "d": c["first_d"]}
                c["cache"], c["scenario"] = CACHE[k // 2], SCEN[k % 2]
                blocks.append(c)
                i += per
            out[name] = blocks
        else:
            out[name] = words[i] if n == 1 else list(words[i:i + n])
            i += n
    if out["magic"] != MAGIC:
        raise ValueError(f"magic {out['magic']:#x}, not VLT1")
    out["adapter"] = adapter
    out["swept"] = swept(out["version"], out["n_max"])
    out["class"] = {"S1": CLASSES[out["s1_class"]], "S2": CLASSES[out["s2_class"]]}
    out["cov_bitmap"] = out.pop("cov")
    out["coverage_bits"] = sum(bin(w).count("1") for w in out["cov_bitmap"])
    for c in out["r"]:
        k = CACHE.index(c["cache"])
        ok = c["lat_n"] and out["cal_lat_n"][k]
        c["irq_wait_cycles"] = max(0, c["lat_max"] - out["cal_lat_min"][k]) if ok else None
    return out


def judge_one(res, scen):
    """the verdict of one scenario by its class: pass / FAIL (within, ours), caught / NOT CAUGHT (a control),
    for a library outside its documentation only what was observed; None where the scenario does not apply"""
    k = res["class"][scen]
    if k == "na":
        return None
    blocks = [c for c in res["r"] if c["scenario"] == scen]
    seen = sum(sum(c["faults"].values()) for c in blocks)
    trials = sum(c["trials"] for c in blocks)
    inside = sum(c["inside"] for c in blocks)
    if not res["done"] or not inside:
        return "incomplete"
    if k == "control":   # where a cache state's places are thinned (swept), caught in each cache state by itself
        apart = any(s["step"] > 1 for s in res.get("swept", {}).values())
        return "caught" if (all(sum(c["faults"].values()) for c in blocks) if apart else seen) else "NOT CAUGHT"
    if k == "outside":
        return (f"outside its documentation; observed in {seen} of {trials} trials: "
                + "; ".join(sorted({t for c in blocks for t in c["faults"]}))) if seen else \
            f"outside its documentation; nothing observed in {trials} trials"
    return "FAIL" if seen else "pass"


def judge(res):
    return {s: v for s in SCEN if (v := judge_one(res, s)) is not None}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    words = [int(w, 16) for w in open(sys.argv[1]).read().split()]
    rec = decode(words, sys.argv[2])
    rec.pop("cov_bitmap")
    print(json.dumps(dict(rec, verdict=judge(rec)), indent=1))


if __name__ == "__main__":
    main()
