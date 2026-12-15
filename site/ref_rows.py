"""Our reference rows (role 'baseline': the pools, CRC, timers and Protocol Buffers references), made at page build.

A reference is timed inside the configurations' own images: its range on a board is the range over every image of the
records the configurations on that board show. The tools write it as a result file of ours; that file names the
records of every library of its day. Here its numbers are made again from the records of the configurations in this
tree, each library's from its own branch's files, so a library not in the tree is not in the range, and no record
outside the tree is read. The tools' result gives the board and its facts (run); its numbers, sources and date are
made here (the pools layout from the configurations' own results). The same rules as the tools' writers (lab/tools/model/write_configs_<kind>.py):
- pools: every library configuration's shown cycles record; per placement its first pass's baseline;
- CRC: the same, of the library configurations of the reference's CRC;
- timers: every other configuration's shown cycles record (ours too); per placement its first pass's baseline;
- Protocol Buffers: every library configuration's shown cycles record; its first pass's reference_cycles, and the
  largest reference_stack over all its images.
"""
import json
import os

LENS = (1, 4, 16, 64, 256, 1024)   # CRC lengths
NS = (1, 10, 100)                  # timers: alarms


def _load(root, path, cache={}):
    p = os.path.join(root, path)
    if p not in cache:
        cache[p] = json.load(open(p, encoding="utf-8"))
    return cache[p]


def _first(rec):
    """placement -> its first pass's run"""
    return {im["place"]: sorted(im["runs"], key=lambda r: r["pass"])[0] for im in rec["images"]}


def _pools(root, srcs, layout):
    per = [x["baseline"] for s in srcs for x in _first(_load(root, s)).values()]
    out = {}
    for cache in ("on", "off"):
        out[cache] = {}
        for k in layout[cache]:
            full = f"init/cache_{cache}" if k == "init" else f"{k}/cache_{cache}"
            vals = [res[full]["mean"] for res in per if res.get(full)]
            out[cache][k] = [round(min(vals), 4), round(max(vals), 4)] if vals else None
    return {"cycles": out}


def _crc(root, srcs, layout):
    per = [x["baseline"] for s in srcs for x in _first(_load(root, s)).values()]

    def rng(vals):
        vals = [v for v in vals if v is not None]
        return [round(min(vals), 4), round(max(vals), 4)] if vals else None
    cyc, pb = {}, {}
    for cache in ("on", "off"):
        cyc[cache], pb[cache] = {}, {}
        for off in (0, 1):
            k = lambda n: f"len{n}/offset{off}/cache_{cache}"   # noqa: E731
            cyc[cache][str(off)] = {str(n): rng([res[k(n)]["mean"] for res in per if k(n) in res]) for n in LENS}
            pb[cache][str(off)] = rng([(res[k(1024)]["mean"] - res[k(256)]["mean"]) / 768
                                       for res in per if k(1024) in res and k(256) in res])
    return {"cycles": {"cycles": cyc, "per_byte": pb}}


def _timers(root, srcs, layout):
    runs, ops = [], set()
    for s in srcs:
        rec = _load(root, s)
        runs += list(_first(rec).values())
        ops |= set(rec["ops"])

    def crange(key):
        vals = [ru["baseline"][key]["mean"] for ru in runs if (ru.get("baseline") or {}).get(key)]
        return [min(vals), max(vals)] if vals else None
    v = {op: {c: {str(n): crange(f"{op}/n{n}/cache_{c}") for n in NS} for c in ("on", "off")} for op in sorted(ops)}
    return {"cycles": {op: x for op, x in v.items() if any(r for c in x.values() for r in c.values())}}


def _protobuf(root, srcs, layout):
    vals, stack = {}, {}
    for s in srcs:
        rec = _load(root, s)
        for im in rec["images"]:
            if im["pass"] == 1:
                for key, c in im["reference_cycles"].items():
                    vals.setdefault(key, []).append(c["mean"])
            for k, v in im["reference_stack"].items():
                m, op = k.split("/")
                stack.setdefault(m, {})[op] = max(v, stack.get(m, {}).get(op, 0))
    cyc = {}
    for key, v in vals.items():
        cache, m, op = key.split("/")
        cyc.setdefault(cache, {}).setdefault(m, {})[op] = {"range": [round(min(v), 2), round(max(v), 2)],
                                                           "raw": [min(v), max(v)]}
    return {"cycles": cyc, "stack": stack}


MAKE = {"pools": _pools, "crc": _crc, "timers": _timers, "protobuf": _protobuf}


def remake(cs, kind, root):
    """cs: [(id, use, {key: result}, ours)] as the kind's generator loads it; the references' cycles (and stack)
    results made again from the shown records of the configurations in this tree, in place; a board where no
    configuration has a record loses its reference result"""
    for _, use, res, mine in cs:
        if not (mine and use.get("role") == "baseline"):
            continue
        if kind == "timers":
            pool = [r for _, u, r, _ in cs if u is not use]
        else:
            pool = [r for _, u, r, m in cs if not m and (kind != "crc" or u.get("crc") == use.get("crc"))]
        for k in [k for k, r in res.items() if r["test"] == "cycles"]:
            r = res[k]
            shown = [x[k] for x in pool if k in x and x[k].get("records_in_release") is not False]
            if not shown:
                for t in ("cycles", "stack"):
                    res.pop(k.replace("cycles|", t + "|", 1), None)
                continue
            srcs = sorted({x["source"][0] for x in shown})
            # keys in the order of the tools' files (written with sorted keys), so the data reads as theirs
            made = json.loads(json.dumps(MAKE[kind](root, srcs, shown[0]["values"]), sort_keys=True))
            date = min(x["date"] for x in shown)
            for t, values in made.items():
                kt = k.replace("cycles|", t + "|", 1)
                if kt in res:
                    res[kt] = dict(res[kt], source=srcs, values=values, date=date)
    return cs
