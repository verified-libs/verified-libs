#!/usr/bin/env python3
"""The two texts about the pools tables, written from the data at page build: the fold-out "What the tables show" on
the results page and the section "What the placements show" on the method page. Each sentence takes its figures and
the configurations it names from the rows and records in the tree (site/pools_data.py's data, the records under
records/pools); a sentence whose condition does not hold, or whose rows are not in the tree, is left out. The page
writer (site/pools_tables.py --write) puts each text between its markers. No library is named here: a sentence names
a configuration by its name in the data.

Overlap is judged on the unrounded means, as on the comparison page; the cycles are written as the tables write them
(whole cycles, pools_tables.range_text).
"""
import json
import os
import textwrap

import config_records
import pools_tables as t

R = t.range_text
PAIR = ("pair/alloc", "pair/free")
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
REPORT = "[report](../../reports/2026-11-26-pools-first-series.md)"


def word(n):
    return WORDS.get(n, str(n))


def ov(a, b):
    return a[0] <= b[1] and b[0] <= a[1]


def series(items, last="and"):
    """a, b and c"""
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {last} " + items[-1]


def oxford(items):
    """a, b, and c (a list whose items hold commas of their own)"""
    items = list(items)
    return items[0] if len(items) == 1 else (" and ".join(items) if len(items) == 2 else ", ".join(items[:-1]) + ", and " + items[-1])


def short(c):
    """a configuration's name as a sentence names it: its name in the data without the language"""
    n, tail = c["name"], f" ({c.get('lang')})"
    return n[:-len(tail)] if c.get("lang") and n.endswith(tail) else n


def op(k):
    return k.split("/")[1]


def wrap(text, first="", rest=""):
    return textwrap.fill(text, width=76, initial_indent=first, subsequent_indent=rest, break_long_words=False,
                         break_on_hyphens=False)


def bullet(head, sentences, after=""):
    return wrap(f"**{head}**{after} " + " ".join(sentences), "- ", "  ")


# ---------------------------------------------------------------------------------------------------------------------
# "What the tables show" (results page)

def tables_md(d):
    B = {b["id"]: b for b in d["boards"]}
    boards = [b["id"] for b in d["boards"]]
    name = lambda b: B[b]["name"]   # noqa: E731
    rows = [r for r in d["rows"] if r["cycles"]]   # the texts are about the timing series: its rows only
    cyc = {(r["board"], r["adapter"]): r["cycles"] for r in rows}
    base = {x["board"]: x["cycles"] for x in d["baseline"]}
    boards = [b for b in boards if b in base]
    conf = {c["adapter"]: c for c in d["configurations"]}
    libs = [c["adapter"] for c in d["configurations"] if c["role"] != "ours"]
    m0 = [b for b in boards if "Cortex-M0+" in B[b]["core"]]
    out = []

    # rows not told apart from the baseline, in pair
    hits = {}
    for (b, a), cy in cyc.items():
        if a in libs and b in base:
            for c in ("on", "off"):
                for k in PAIR:
                    if cy[c].get(k) and base[b][c].get(k) and ov(cy[c][k], base[b][c][k]):
                        hits.setdefault(a, set()).add((b, c, k))
    s = []
    for a in sorted(hits, key=lambda a: (-len(hits[a]), short(conf[a]).lower())):
        h, nm = hits[a], short(conf[a])
        whole = [k for k in PAIR if h == {(b, c, k) for b in boards for c in ("on", "off")}]
        if whole and len(boards) > 1:
            k, other = whole[0], next(x for x in PAIR if x != whole[0])
            b0 = boards[0]
            lst = ", ".join(f"{name(b)} {R(cyc[(b, a)]['on'][k])} against {R(base[b]['on'][k])}" for b in boards)
            s.append(f"In `pair`, the {op(k)} range of {nm} overlaps the baseline's on {'all ' + word(len(boards)) + ' boards' if len(boards) > 2 else 'both boards'}, "
                     f"with the cache on and off (cache on: {lst}); its {op(other)} does not ({name(b0)}, cache on: "
                     f"{R(cyc[(b0, a)]['on'][other])} against {R(base[b0]['on'][other])}).")
            continue
        parts = []
        per = {}
        for b, c, k in h:
            per.setdefault(b, {}).setdefault(c, set()).add(k)
        for b in sorted(per, key=lambda b: (-sum(len(v) for v in per[b].values()), boards.index(b))):
            def what(ks):
                return "both `pair` figures" if len(ks) == 2 else f"`pair` {op(next(iter(ks)))}"

            def vals(c, ks):
                ks = [k for k in PAIR if k in ks]
                return (" and ".join(R(cyc[(b, a)][c][k]) for k in ks) + " against " +
                        " and ".join(R(base[b][c][k]) for k in ks))
            cs = per[b]
            if set(cs) == {"on", "off"} and cs["on"] == cs["off"]:
                parts.append(f"in {what(cs['on'])} on the {name(b)}, with the cache on ({vals('on', cs['on'])}) and off "
                             f"({vals('off', cs['off'])})")
            else:
                for c in [x for x in ("on", "off") if x in cs]:
                    parts.append(f"in {what(cs[c])} on the {name(b)} with the cache {c} ({vals(c, cs[c])})")
        s.append(f"{nm} overlaps the baseline " + ("; ".join(parts[:-1]) + "; and " + parts[-1] if len(parts) > 1 else parts[0]) + ".")
    s.append("No other library's `pair` figure overlaps the baseline's." if hits else
             "No library's `pair` figure overlaps the baseline's.")
    out.append(bullet("Not told apart from the reference free list.", s))

    # our row with interrupts off around the reference (ours: role 'ours' in the data)
    ours = [c for c in d["configurations"] if c["role"] == "ours"]
    if len(ours) == 1 and any((b, ours[0]["adapter"]) in cyc for b in boards):
        o = ours[0]["adapter"]
        nm = ours[0]["name"][:-len(" (ours)")] if ours[0]["name"].endswith(" (ours)") else ours[0]["name"]
        apart, other = [], []
        for b in boards:
            if (b, o) not in cyc:
                continue
            p, q = cyc[(b, o)]["on"], base[b]["on"]
            (other if any(ov(p[k], q[k]) for k in PAIR) else apart).append(b)
        s = [f'Our row "{nm}" is the baseline\'s free list with interrupts off (PRIMASK) around each call; the two rows '
             "differ by that lock and by where their code lies (the baseline is in every image's fixed part)."]
        if apart:
            items = []
            for i, b in enumerate(apart):
                p, q = cyc[(b, o)]["on"], base[b]["on"]
                items.append(f"{R(p['pair/alloc'])} and {R(p['pair/free'])} against {'the baseline' + chr(39) + 's ' if i == 0 else ''}"
                             f"{R(q['pair/alloc'])} and {R(q['pair/free'])} on the {name(b)}")
            s.append(f"With the cache on, in `pair`, our row gives {oxford(items)}.")
        for b in other:
            p, q = cyc[(b, o)]["on"], base[b]["on"]

            def desc(k):
                x, y = p[k], q[k]
                if ov(x, y):
                    return f"overlaps the baseline's ({R(x)} against {R(y)})"
                if x[0] > y[1]:
                    return f"begins {x[0] - y[1]:.2f} cycles above the baseline's ({R(x)} against {R(y)})"
                return f"ends {y[0] - x[1]:.2f} cycles below the baseline's ({R(x)} against {R(y)})"
            s.append(f"On the {name(b)} its alloc range {desc('pair/alloc')}, and its free range {desc('pair/free')}.")
        out.append(bullet("Interrupts off around the reference.", s))

    # a library's own lock
    out.append(bullet("A library's own lock is not measured apart.", [
        'The column "Lock as built" gives each configuration\'s lock. No build of a library without its lock was run, '
        "so a library's lock is in its figures together with the rest of its code, and two libraries with different "
        "locks differ in both."]))

    # the cache
    rws = lambda b: [cy for (bb, _), cy in cyc.items() if bb == b] + [base[b]]   # noqa: E731
    up = [b for b in boards if all(cy["off"][k][0] > cy["on"][k][1] for cy in rws(b) for k in PAIR if cy["off"].get(k) and cy["on"].get(k))]
    s = []
    if up:
        s.append("With the cache off, every `pair` figure, the baseline's included, is higher than with the cache on on "
                 + series(f"the {name(b)}" for b in up) + ".")
    if "pico2" in up:
        rat = [x for cy in rws("pico2") for k in PAIR if cy["off"].get(k) and cy["on"].get(k)
               for x in (cy["off"][k][0] / cy["on"][k][1], cy["off"][k][1] / cy["on"][k][0])]
        s.append(f"On the {name('pico2')}, whose code is then read from the external QSPI flash on every fetch "
                 f'([CRC method](method-crc.md), "What is measured"), each is {min(rat):.0f} to {max(rat):.0f} times its '
                 f"figure with the cache on (the baseline's alloc: {R(base['pico2']['off']['pair/alloc'])} against "
                 f"{R(base['pico2']['on']['pair/alloc'])}).")
    low = [b for b in m0 if b not in up]
    if low:
        mx = [max(cy["off"][k][1] / cy["on"][k][0] for cy in rws(b) for k in PAIR if cy["off"].get(k) and cy["on"].get(k)) for b in low]
        x = (f"On {series('the ' + name(b) for b in low)} a cache-off figure is at most "
             f"{series(f'{v:.2f}' for v in mx)} times its cache-on figure")
        if all(base[b]["off"]["pair/free"] == base[b]["on"]["pair/free"] for b in low):
            x += (", and the baseline's free is the same in both ("
                  + series(R(base[b]["on"]["pair/free"]) for b in low) + ")")
        s.append(x + ".")
    if s:
        out.append(bullet("The cache.", s))

    # the Cortex-M0+ boards and the bytes
    fl = {(r["board"], r["adapter"]): r["flash_bytes"] for r in rows if r["flash_bytes"] is not None}
    ram = {(r["board"], r["adapter"]): r["ram_bytes"] for r in rows if r["ram_bytes"] is not None}
    ads = sorted({a for _, a in fl})
    spread = {a: (min(v), max(v)) for a in ads for v in [[fl[(b, a)] for b in boards if (b, a) in fl]] if v}
    by_spread = sorted(spread, key=lambda a: (-(spread[a][1] - spread[a][0]), a))
    m0_big = None
    if m0:
        s = []
        notb = [c for c in d["configurations"] if c["role"] != "ours"
                and all(any(x["id"] == b and x.get("why") for x in c["use"]["boards"]) for b in m0)]
        for c in notb:
            s.append(f"{short(c)} is not built for {'them' if len(m0) > 1 else 'it'}; its row says why.")
        # the configuration whose flash on the Cortex-M0+ boards exceeds its largest figure on the other boards by the most
        over = {}
        for a in ads:
            v0 = [fl[(b, a)] for b in m0 if (b, a) in fl]
            v1 = [fl[(b, a)] for b in boards if b not in m0 and (b, a) in fl]
            if v0 and v1 and max(v0) > max(v1):
                over[a] = (max(v0) - max(v1), v0, v1)
        if over:
            a = max(over, key=lambda x: (over[x][0], x))
            _, v0, v1 = over[a]
            m0_big = a
            s.append(f"{short(conf[a])} takes {R([min(v0), max(v0)])} flash bytes there against {R([min(v1), max(v1)])} on "
                     f"the other {word(len(v1))} boards (its lock as built: {conf[a].get('lock')}).")
        same = [b for b in m0 if all(v[0] == v[1] for cy in rws(b) for v in cy["off"].values() if v)]
        for b in same:
            s.append(f"On the {name(b)} every figure with the cache off is the same at all eight placements.")
        if s:
            out.append(bullet(f"The {word(len(m0))} Cortex-M0+ board{'s' if len(m0) > 1 else ''}", s,
                              f" ({', '.join(name(b) for b in m0)})."))
    s = []
    if ads and all(len({ram[(b, a)] for b in boards if (b, a) in ram}) == 1 for a in ads if any((b, a) in ram for b in boards)):
        s.append(f"A configuration's RAM bytes are the same on all {word(len(boards))} boards.")
    rest = [a for a in by_spread if a != m0_big]
    if rest:
        a = rest[0]
        x = (f"{'Its' if s else 'A configuration' + chr(39) + 's'} flash bytes differ between the boards by at most "
             f"{spread[a][1] - spread[a][0]} ({short(conf[a])}: {spread[a][0]}–{spread[a][1]})")
        if m0_big:
            x += f", but for {short(conf[m0_big])}'s ({spread[m0_big][0]}–{spread[m0_big][1]}, above)"
        s.append(x + ".")
    if s:
        out.append(bullet("The bytes.", s))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------------------------
# "What the placements show" (method page)

def records(root):
    """board directory -> the records of records/pools, each replaced by its configuration's newest own copy
    (site/config_records.py: the libraries' and ours, as the pools tables read them)"""
    recs = {}
    top = os.path.join(root, "records/pools")
    for d in sorted(x for x in os.listdir(top) if os.path.isdir(os.path.join(top, x))):
        for p in config_records.files(root, "pools", d):
            recs.setdefault(d, []).append(json.load(open(p, encoding="utf-8")))
    return recs


def placements_md(d, recs):
    B = {b["records_dir"]: b for b in d["boards"]}
    dirs = [b["records_dir"] for b in d["boards"] if b["records_dir"] in recs]
    name = lambda x: B[x]["name"]   # noqa: E731
    conf = {c["adapter"]: c for c in d["configurations"]}
    nm = lambda a: short(conf[a]) if a in conf else a   # noqa: E731
    paras = []

    # where the figures are from: the series' commit, and a configuration's records of another run
    commits = {}
    for x in dirs:
        for r in recs[x]:
            commits.setdefault(r["bench_commit"], []).append(r)
    start = lambda r: min(x["time"] for im in r["images"] for x in im["runs"])   # noqa: E731  (a record's first run)
    main = min(commits, key=lambda c: min(start(r) for r in commits[c]))   # the first series: the oldest run
    later = {}   # a configuration -> {(date, board directory)} of its records of another run
    for x in dirs:
        for r in recs[x]:
            if r["bench_commit"] != main:
                later.setdefault(r["adapter"], set()).add((start(r)[:10], x))
    groups = {}   # the configurations with the same dates on the same boards, named in one clause
    for a, v in later.items():
        groups.setdefault(frozenset(v), []).append(a)
    s = (f"The figures in this section are those of the first series ({REPORT}), from the records under "
         "[`records/pools`](../../records/README.md)")
    extra = []
    for v, ads in sorted(groups.items(), key=lambda g: min(nm(a).lower() for a in g[1])):
        ads = sorted(ads, key=lambda a: nm(a).lower())
        bds = [x for x in dirs if any(b == x for _, b in v)]
        if any("," in nm(a) for a in ads):   # a name with a comma: no possessives, the names apart by semicolons
            ns = [nm(a) for a in ads]
            who = "those of " + (ns[0] if len(ns) == 1 else "; ".join(ns[:-1]) + " and " + ns[-1])
        else:
            who = series([f"{nm(a)}'s" for a in ads])
        extra.append(f"{who} are from {'their' if len(ads) > 1 else 'its'} records of "
                     f"{series(sorted({dt for dt, _ in v}))} on {series(['the ' + name(x) for x in bds])}")
    paras.append(wrap(s + ("; " + "; ".join(extra) if extra else "") + "."))

    # the passes
    diff, total = {}, {}
    for x in dirs:
        n, ds = 0, []
        for r in recs[x]:
            for im in r["images"]:
                p = {y["pass"]: y for y in im["runs"]}
                if 1 not in p or 2 not in p:
                    continue
                for part in ("results", "baseline"):
                    for k, v in p[1][part].items():
                        if v is None:
                            continue
                        n += 1
                        w = p[2][part][k]
                        if v["mean"] != w["mean"]:
                            ds.append((abs(v["mean"] - w["mean"]) / v["mean"] * 100, r["adapter"], part, k, v["min"] == w["min"]))
        diff[x], total[x] = ds, n
    same_base = all(len(v) == 1 for x in dirs for pas in (1, 2) for v in _baseline_seen(recs[x], pas).values())
    moved = [x for x in dirs if diff[x]]
    still = [x for x in dirs if not diff[x]]
    head = ("**The measurement repeats.**" if not moved else
            f"**The measurement repeats, but for {word(len(moved))} board{'s' if len(moved) > 1 else ''}.**")
    s = [head]
    if still:
        s.append(f"On {word(len(still))} of the {word(len(dirs))} boards every mean of the series is the same in both passes"
                 + (", and the baseline measures the same in every image of a board." if same_base else "."))
    for x in moved:
        ds = diff[x]
        worst = max(ds)
        scope = ""
        if all(y[2] == "results" for y in ds) and all(y[3].endswith("cache_on") for y in ds):
            scope = " all of them a configuration's and with the cache on,"
        k = worst[3].rsplit("/", 1)[0]
        what = f"`{k.split('/')[0]}` {k.split('/')[1]}" if "/" in k else f"`{k}`"
        s.append(f"On the {name(x)}, {len(ds)} of {total[x]} means differ between the passes,{scope} by at most "
                 f"{worst[0]:.1f} % ({nm(worst[1])}, {what}); the shortest call is the same in both passes"
                 + ("." if len(ds) == 1 and ds[0][4] else f" in all {len(ds)}." if all(y[4] for y in ds)
                    else f" in {sum(y[4] for y in ds)} of the {len(ds)}."))
    s.append("The tables show the first pass.")
    paras.append(wrap(" ".join(s)))

    # the first call, first pass
    best = {}
    for x in dirs:
        for r in recs[x]:
            for im in r["images"]:
                run = next((y for y in im["runs"] if y["pass"] == 1), None)
                if not run:
                    continue
                for part in ("results", "baseline"):
                    for k, v in run[part].items():
                        if not v or v["count"] < 2:
                            continue
                        wo = (v["mean"] * v["count"] - v["first"]) / (v["count"] - 1)
                        add = (v["mean"] - wo) / wo * 100
                        if add > best.get(x, (-1,))[0]:
                            best[x] = (add, r["adapter"] if part == "results" else "baseline", k, v["first"], v["mean"])
    s = ["**A mean includes the first call.** Each scenario's mean is over all its calls, the first included. Per image "
         "the baseline runs first, then the configuration; each with the cache off, then on; each time `init`, then the "
         'six scenarios in the order of the table under "What is measured" (`kinds/pools/bench/main.c`, `run_all`).']
    big = sorted([x for x in dirs if best.get(x, (0,))[0] >= 1], key=lambda x: -best[x][0])
    small = [x for x in dirs if x not in big]
    if big:
        a = best[big[0]]
        k = a[2].rsplit("/", 1)[0]
        what = (f"`{k.split('/')[0]}` {k.split('/')[1]}" if "/" in k else f"`{k}`") + (" with the cache on" if a[2].endswith("cache_on") else " with the cache off")
        who = "the baseline" if a[1] == "baseline" else nm(a[1])
        parts = [f"at most {a[0]:.1f} % to a mean on the {name(big[0])} ({who}, {what}: a first call of {a[3]} cycles in a "
                 f"mean of {a[4]:.0f})"] + [f"at most {best[x][0]:.1f} % on the {name(x)}" for x in big[1:]]
        if small:
            parts.append(f"less than 1 % on the other {word(len(small))} boards")
        s.append("The first call adds " + (", ".join(parts[:-1]) + ", and " + parts[-1] if len(parts) > 1 else parts[0]) + ".")
    elif small:
        s.append("The first call adds less than 1 % to a mean on every board.")
    paras.append(wrap(" ".join(s)))

    # the spread over the placements, init aside
    Bid = {b["id"]: b for b in d["boards"]}
    order = [b["id"] for b in d["boards"]]
    sp = {}
    for r in d["rows"]:
        if not r["cycles"]:
            continue
        for c in ("off", "on"):
            for k, v in r["cycles"][c].items():
                if k == "init" or not v:
                    continue
                s_ = (v[1] - v[0]) / v[0] * 100
                if s_ > sp.get((r["board"], c), (-1,))[0]:
                    sp[(r["board"], c)] = (s_, r["adapter"], k, v)
    s = ["**Where the code lies moves the numbers more than repetition does.** The same configuration, built eight "
         "times with its code moved by 0, 4 ... 28 bytes, gives different means."]
    off = [b for b in order if (b, "off") in sp]
    if off:
        nz = [b for b in off if round(sp[(b, "off")][0]) > 0]
        zero = [b for b in off if b not in nz]
        x = "With the cache off the largest spread over the eight placements, `init` aside, is "
        if nz:
            top = max(nz, key=lambda b: sp[(b, "off")][0])
            w = sp[(top, "off")]
            items = [f"{sp[(b, 'off')][0]:.0f} % on the {Bid[b]['name']}" for b in nz if b != top]
            items.append(f"{w[0]:.0f} % on the {Bid[top]['name']} ({nm(w[1])}, `{w[2].split('/')[0]}` {w[2].split('/')[1]}: {R(w[3])})")
            x += series(items)
            if zero:
                x += "; on " + series("the " + Bid[b]["name"] for b in zero) + " it is 0, every figure the same at all eight placements"
            s.append(x + ".")
        on = [b for b in order if (b, "on") in sp]
        if on:
            s.append("With the cache on it is at most " + series(f"{sp[(b, 'on')][0]:.0f} % on the {Bid[b]['name']}" for b in on) + ".")
    s.append('The CRC kind\'s numbers move with the placement in the same way ([CRC method](method-crc.md), "What the '
             'placements show").')
    paras.append(wrap(" ".join(s)))
    worst_off = max(off, key=lambda b: sp[(b, "off")][0]) if off else None
    s = ("**What this means for the tables.** A difference between two configurations is a difference only where their "
         "ranges over the eight placements do not overlap. Every table therefore shows the range"
         + (f", and a single placement says little on the {Bid[worst_off]['name']} with the cache off" if worst_off else "")
         + ". What the tables show, row by row, is on the [results page](results-pools.md#what-the-tables-show).")
    paras.append(wrap(s))
    return "\n\n".join(paras) + "\n"


def _baseline_seen(rs, pas):
    seen = {}
    for r in rs:
        for im in r["images"]:
            run = next((x for x in im["runs"] if x["pass"] == pas), None)
            if run:
                for k, v in run["baseline"].items():
                    if v:
                        seen.setdefault(k, set()).add(v["mean"])
    return seen
