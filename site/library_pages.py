"""One page per library (lib-<name>.html): what was measured of it, in every kind it has a part in, for a reader who
comes from a search with the library's name.

Written by site/build.py from the kinds' data files (site/kinds.json "data") and the units of the tree (libs/<library>/
<kind>/<unit>/unit.tsv: the library's address, its configurations and whether they are shown). Nothing here is written
for a single library: one that is taken out of the release has no unit in the tree and no row in the data, so it has no
page. A library with ring buffers keeps the page site/capability_pages.py writes, at its address, with its numbers and
its other kinds' sections added. A kind gives its part by a function in PARTS (its data, the library's configurations ->
jobs); everything else is shared. The boards stand in the pages' order and the configurations in the data's."""
import glob
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import capability_pages   # noqa: E402
import crypto_tables      # noqa: E402  (the words of the kinds' results tables)
import kindgen            # noqa: E402
import kinds_registry     # noqa: E402
import pools_tables       # noqa: E402
import timers_tables      # noqa: E402
import tools_version      # noqa: E402

DASH = "–"
LONG = 30   # a table with more rows than this is folded, a fold per board
rtext, btext, F0, F1 = kindgen.rtext, kindgen.btext, kindgen.F0, kindgen.F1


def e(s):
    return html.escape(str(s), quote=True)


def num(v):
    """a whole number with its thousands, as in running text"""
    return f"{v:,}"


def join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def md(s):
    """a note's text (markdown in the data): `code` and links, the rest escaped"""
    return re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', re.sub(r"`([^`]+)`", r"<code>\1</code>", e(s)))


# ---- which libraries there are ----
def units(root):
    """{library directory: {unit kind: (its address, {its configurations})}} of the units shown in the comparisons"""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "libs/*/*/*/unit.tsv"))):
        lib = os.path.relpath(p, root).split(os.sep)[1]
        for line in open(p, encoding="utf-8"):
            f = line.rstrip("\n").split("\t")
            if line.startswith("#") or len(f) < 5 or f[4] != "shown":
                continue
            _, ids = out.setdefault(lib, {}).setdefault(f[1], (re.sub(r"\.git$", "", f[2]), set()))
            ids.update(f[3].split(";"))
    return out


# ---- names ----
def bare(name):
    """a configuration's name without its language at the end"""
    return re.sub(r" \([^()]*\)$", "", name)


def common(names):
    """the words the names begin with, all of them, as the first writes them ("" where there are none)"""
    a = names[0]
    k = 0
    while k < len(a) and all(k < len(x) and x[k].casefold() == a[k].casefold() for x in names):
        k += 1
    inside = lambda x: 0 < k < len(x) and x[k - 1].isalnum() and (x[k].isalnum() or x[k] == "_")
    while k and any(inside(x) for x in names):
        k -= 1
    return a[:k].rstrip(" ,-_")


def short(name, lib):
    """a configuration's name on its library's own page: without the library's at the front, where that leaves a name"""
    if name.casefold().startswith(lib.casefold()):
        rest = name[len(lib):].lstrip(" ,")
        if rest and rest[0].isalpha() and not name[len(lib)].isalnum():   # a version or a language alone is no name
            return rest
    return name


# ---- parts shared by the kinds ----
def board_cell(name, core, mhz):
    core = core[core.find("Cortex"):].rstrip(")") if "Cortex" in core else core
    return ("html", f'{e(name)}<div class="sub">{e(core)}, {mhz:.4g} MHz</div>', name)


def record(path, word="record"):
    return ("record", path, word)


def over_boards(vals, unit, fmt=F1):
    """[(board, [lo, hi])] -> "70.1 cycles per byte (A) to 171.4 (B)"; one value where there is one, None where none"""
    vals = [(b, v) for b, v in vals if v]
    if not vals:
        return None
    lo, hi = min(vals, key=lambda x: x[1][0]), max(vals, key=lambda x: x[1][1])
    a, z = fmt(lo[1][0]), fmt(hi[1][1])
    if len(vals) == 1 or a == z:
        return f"{a} {unit}" + (f" ({lo[0]})" if len(vals) == 1 else "")
    return f"{a} {unit} ({lo[0]}) to {z} ({hi[0]})"


def nums(xs, unit):
    """[bytes] -> "3,020 to 4,184 bytes of flash"; None where none is known"""
    xs = sorted({x for x in xs if x is not None})
    return f"{num(xs[0])}{'' if xs[0] == xs[-1] else ' to ' + num(xs[-1])} {unit}" if xs else None


def on_boards(k):
    return f"on {k} board{'' if k == 1 else 's'}"


def note(x):
    w = x.get("where")
    src = "" if not w else (f' <span class="sub">(<a href="{e(w)}">{e(w[8:])}</a>)</span>' if w.startswith("https://")
                            else f' <span class="sub">({e(w)})</span>')
    return md(x.get("md") or x["text"]) + src


def built(cs, name, options=None):
    """the notes of a kind's configurations: those all of them have once, then each one's own"""
    notes = {id(c): ([c["build_note"]] if c.get("build_note") else []) + list(c.get("notes") or []) for c in cs}
    shared = [x for x in notes[id(cs[0])] if all(x in notes[id(c)] for c in cs)] if len(cs) > 1 else []
    items = ["Every configuration:<ul>" + "".join(f"<li>{note(x)}</li>" for x in shared) + "</ul>"] if shared else []
    for c in cs:
        own = [x for x in notes[id(c)] if x not in shared]
        how = options(c) if options else None
        if own or how:
            items.append(f"<strong>{e(short(c['name'], name))}</strong>" + (f": {how}" if how else ":")
                         + ("<ul>" + "".join(f"<li>{note(x)}</li>" for x in own) + "</ul>" if own else ""))
    return items


# ---- the kinds: (data, configurations of the library, its name) -> jobs ----
def rb(D, confs, name):
    boards = sorted(D["boards"], key=lambda b: kindgen.page_key(b["name"], b["id"]))
    head = ["Board", "Configuration", "Push, cycles", "Pop, cycles", "Block of 64 bytes, cycles per byte",
            "Code bytes", "RAM bytes", "Results"]
    rows = []
    for b in boards:
        for l in confs:
            sp, z = (l["results"].get(f"{t}|{b['id']}||1") for t in ("speed", "size"))
            if not sp and not z:
                continue
            rg = (sp or {}).get("range") or {}
            rows.append([board_cell(b["name"], b["core"], b["clock_mhz"]), short(l["name"], name)]
                        + [rtext(rg.get(k), f) for k, f in (("push", F0), ("pop", F0), ("block", F1))]
                        + [btext(z["flash"]) if z else DASH, btext(z["ram"]) + (" + heap" if z.get("heap") else "") if z else DASH,
                           record((sp or z)["file"], "result")])
    return [{"what": "ring buffer", "name": "Speed and size", "lead": [], "tables": [(None, head, rows)] if rows else [], "built": []}]


def crc(D, cs, name):
    rows_of = lambda c: [(b, r) for b in D["boards"] for r in D["rows"] if r["board"] == b["id"] and r["adapter"] == c["adapter"]]
    lead, rows = [], []
    for c in cs:
        rs = rows_of(c)
        v = over_boards([(b["name"], r["per_byte"]["on"]["0"]) for b, r in rs], "cycles per byte")
        where = re.split("[ ,]", c["table"] or "")[0]   # "flash, computed at compile time", "RAM (copied at start by the image)"
        lead.append((c, f"{c['crc']}, {c['class']}" + (f", the table in {where}: " if where in ("flash", "RAM") else ": "),
                     f"{v} with the cache on; " + join(filter(None, [nums([r["flash_bytes"] for _, r in rs], "bytes of flash"),
                                                                    nums([r["ram_bytes"] for _, r in rs if r["ram_bytes"]], "bytes of RAM")])) + f" {on_boards(len(rs))}."))
    for b in D["boards"]:
        for c in cs:
            for bb, r in rows_of(c):
                if bb is b:
                    rows.append([board_cell(b["name"], b["core"], b["clock_hz"] / 1e6), short(c["name"], name), c["crc"], c["class"], c["table"]]
                                + [rtext(r["per_byte"][x]["0"], F1) for x in ("on", "off")] + [rtext(r["cycles"][x]["0"]["16"]) for x in ("on", "off")]
                                + [btext(r["flash_bytes"]), btext(r["ram_bytes"]), record(r["record"])])
    head = ["Board", "Configuration", "CRC", "Algorithm", "Table", "Cycles per byte, cache on", "Cycles per byte, cache off",
            "16 bytes, cycles, cache on", "16 bytes, cycles, cache off", "Flash bytes", "RAM bytes", "Record"]
    return [{"what": "CRC", "name": "CRC calculation", "lead": lead, "tables": [(None, head, rows)], "built": built(cs, name)}]


def pools(D, cs, name):
    key = pools_tables.SUMMARY
    rows_of = lambda c: [(b, r) for b in D["boards"] for r in D["rows"] if r["board"] == b["id"] and r["adapter"] == c["adapter"]]
    lead, rows = [], []
    for c in cs:
        rs = [(b, r) for b, r in rows_of(c) if r["cycles"]]
        if rs:
            of = lambda op: over_boards([(b["name"], r["cycles"]["on"][f"{key}/{op}"]) for b, r in rs], "cycles", F0)
            lead.append((c, "", f"alloc {of('alloc')}, free {of('free')}, with the cache on; "
                         + join(filter(None, [nums([r["flash_bytes"] for _, r in rs], "bytes of flash"),
                                              nums([r["ram_bytes"] for _, r in rs if r["ram_bytes"]], "bytes of RAM beyond the blocks")])) + f" {on_boards(len(rs))}."))
    for b in D["boards"]:
        for c in cs:
            for bb, r in rows_of(c):
                if bb is not b:
                    continue
                cy, isr = r["cycles"], r.get("isr")
                rows.append([board_cell(b["name"], b["core"], b["clock_hz"] / 1e6), short(c["name"], name), c.get("lock") or DASH]
                            + ([rtext(cy["on"]["init"])] + [rtext(cy[x][f"{key}/{o}"]) for x in ("on", "off") for o in pools_tables.OPS] if cy else [DASH] * 5)
                            + ([btext(r["flash_bytes"]), btext(r["ram_bytes"])] if cy else [DASH] * 2)
                            + [isr["text"] if isr else "not applicable" if not c["use"]["interrupts"] else DASH, record(r["record"])])
    head = ["Board", "Configuration", "Lock as built", "Init, cycles, cache on", "Alloc, cycles, cache on", "Free, cycles, cache on",
            "Alloc, cycles, cache off", "Free, cycles, cache off", "Flash bytes", "RAM bytes beyond the blocks",
            "Observed with an interrupt at every cycle of a call", "Record"]
    says = lambda c: "documented use from interrupts: " + md(pools_tables.claim_cell(c["documented_interrupts"])) if c.get("documented_interrupts") else None
    return [{"what": "memory pool", "name": "Memory pool", "lead": lead,
             "intro": f"{D['blocks']} blocks of {D['block_size']} bytes; {dict(pools_tables.SCENARIOS)[key]}.",
             "tables": [(None, head, rows)], "built": built(cs, name, says)}]


def timers(D, cs, name):
    ids, sweep, sizes, cycles = [c["adapter"] for c in cs], [], [], []
    nm = {c["adapter"]: short(c["name"], name) for c in cs}
    fact = {b["name"]: board_cell(b["name"], b["desc"][b["desc"].rfind("("):].strip("()").split(", ")[-1], b["mhz"]) for b in D["boards"]}
    for b in D["boards"]:
        for a in ids:
            c = D["cells"].get(b["name"], {}).get(a)
            if c:
                sweep.append([fact[b["name"]], nm[a], c["S1"]["text"], c["S2"]["text"], c["wait"], c["coverage"],
                              record(c["record"]) if c.get("record") else DASH])
            z = D["sizes"].get(b["name"], {}).get("rows", {}).get(a)
            if z:
                sizes.append([fact[b["name"]], nm[a], z["flash"], z["ram_static"], z["ram_per_alarm"], z["stubs"], record(z["record"])])
            t = D["cycles"].get(b["name"], {}).get("rows", {}).get(a)
            for op, text in timers_tables.OPS:
                if t and op in t["ops"]:
                    cycles.append([fact[b["name"]], nm[a], text] + t["ops"][op] + [record(t["record"])])
    ns = [f"{n} pending, cache {x}" for x in ("on", "off") for n in timers_tables.CYCLE_NS]
    said = [[nm[r["adapter"]], r["point"], r["documented"], r["source"], r["class"]] for r in D["claims"] if r["adapter"] in ids]
    left = sorted({D["cycles"][b]["not_timed"][a] or f"{nm[a]} is not timed per call" for b in D["cycles"] for a in ids if a in D["cycles"][b]["not_timed"]})
    return [{"what": "software timers", "name": "Software timers", "lead": [],
             "intro": "What the library documents, with an interrupt at every cycle of a start or a stop. A point it documents is judged; "
                      "a point it says nothing about is only observed and reported.",
             "tables": [("The interrupt sweep", ["Board", "Configuration", "Timer interrupt runs the expiry (S1)", "Interrupt starts or stops an alarm (S2)",
                                                 "Longest wait of an interrupt, cache off / on (cycles)", "Instructions reached by an interrupt", "Record"], sweep),
                        ("Flash and RAM", ["Board", "Configuration", "Flash (bytes)", "RAM, static (bytes)", "RAM per alarm (bytes)",
                                           "Kernel stubs, counted apart (bytes)", "Record"], sizes),
                        ("Cycles per call", ["Board", "Configuration", "Operation"] + ns + ["Record"], cycles),
                        ("What the library documents", ["Configuration", "Point", "What it documents", "Source", "Class"], said)],
             "after": [f"Not timed: {x}." for x in left], "built": built(cs, name)}]


def protobuf(D, cs, name):
    sizes, cycles, lead = [], [], []
    msgs = [(m["id"], m["name"]) for m in D["msgs"]]
    for c in cs:
        rs = [b["rows"][c["adapter"]] for b in D["boards"] if c["adapter"] in b["rows"]]
        h = c.get("host")
        lead.append((c, "", join(filter(None, [nums([r["sizes"]["flash"] for r in rs], "bytes of flash"), nums([r["sizes"]["ram_static"] for r in rs], "bytes of static RAM")]))
                     + f" {on_boards(len(rs))}." + (f" The host tests' cases: {h['summary']['text']}. Fuzzing: {h['fuzz']['text']}." if h else "")))
        for b in D["boards"]:
            r = b["rows"].get(c["adapter"])
            if not r:
                continue
            bd = board_cell(b["name"], b["core"], b["mhz"])
            k = r["checks"]
            sizes.append([bd, r["sizes"]["flash"], r["sizes"]["flash_text"], r["sizes"]["ram_static"], k["host"], k["guards"]["text"], k["read"]["text"], record(r["record"])])
            for m, mn in msgs:
                on, off = (r["cycles"].get(x, {}).get(m) for x in ("on", "off"))
                if on or off:
                    st = r["stack"].get(m)
                    cycles.append([bd, mn] + [y[o]["text"] if y else DASH for y in (on, off) for o in ("encode", "decode")]
                                  + [f"{st['encode']} / {st['decode']}" if st else DASH, r["enc_len"].get(m, DASH), record(r["record"])])
    return [{"what": "Protocol Buffers", "name": "Protocol Buffers", "lead": lead,
             "tables": [("Flash, RAM and checks", ["Board", "Flash (bytes)", "Of which", "Static RAM (bytes)", "The host tests on the board", "Guard words", "Read check", "Record"], sizes),
                        ("Cycles and stack per call", ["Board", "Message", "Encode, cache on", "Decode, then read, cache on", "Encode, cache off", "Decode, then read, cache off",
                                                       "Stack, encode / decode (bytes)", "Encoded size (bytes)", "Record"], cycles)],
             "built": built(cs, name)}]


def answers(c, rs, facts):
    """the known answers of a configuration in a sentence: once where every board gives all of the same number"""
    per = [(facts[r["board"]]["name"], sum(s["passed"] for s in r["kat"]["sets"]), sum(s["vectors"] for s in r["kat"]["sets"])) for r in rs]
    h = [sum(s[k] for s in c["host_kat"]["sets"]) for k in ("passed", "vectors")] if c["host_kat"] else None
    if all(a == b and b == per[0][2] for _, a, b in per) and (not h or h[0] == h[1]):
        return (f"Every known answer given {on_boards(len(per)) if len(per) == 1 else f'on all {len(per)} boards measured' if len(per) < 6 else 'on all 6 boards'} "
                f"({num(per[0][2])}{' on each' if len(per) > 1 else ''})" + (f" and on the host ({num(h[1])})." if h else "."))
    return ("Known answers given: " + "; ".join(f"{b} {num(x)} of {num(y)}" for b, x, y in per) + (f"; the host {num(h[0])} of {num(h[1])}" if h else "") + ".")


def crypto(D, cs, name):
    jobs, verb = [], {"seal": " to seal", "open": " to open", None: ""}
    rows_of = lambda c, b: [r for r in D["rows"] if r["board"] == b and r["config"] == c["id"]]
    for p in D["primitives"]:
        mine = [c for c in cs if c["primitive"] == p["id"]]
        if not mine:
            continue
        tabs, lead, body = crypto_tables.tables_of(D, p["id"]), [], []
        for c in mine:
            rs = [r for b in D["boards"] for r in rows_of(c, b) if not r.get("not_tested")]
            t = tabs[0]
            v = over_boards([(D["facts"][r["board"]]["name"], (r.get(t["cpb"]) or {}).get("on")) for r in rs], "cycles per byte")
            lead.append((c, "", f"{v}{verb[t['id']]} with the cache on; " + join(filter(None, [nums([r["flash_bytes"] for r in rs], "bytes of flash"),
                                nums([r["ram_bytes"] for r in rs if r["ram_bytes"]], "bytes of RAM"), nums([r.get("stack_bytes") for r in rs], "bytes of stack")]))
                         + f" {on_boards(len(rs))}. {answers(c, rs, D['facts'])}"))
        setup = any(c.get("key_setup") for c in mine)
        at64 = [(t, op) for t in tabs for op, _ in t["ops"] if op.endswith(":64")]
        named = lambda t, s: f"{t['name']}, {s}" if t["name"] else s[0].upper() + s[1:]
        head = (["Board", "Configuration", "Known answers"] + [named(t, f"cycles per byte, cache {x}") for t in tabs for x in ("on", "off")]
                + (["Key setup, cycles"] if setup else []) + [named(t, "64 bytes, cycles") for t, _ in at64]
                + ["Flash bytes", "RAM bytes", "Context bytes", "Stack bytes", "Record"])
        for b in D["boards"]:
            f = D["facts"][b]
            for c in mine:
                for r in rows_of(c, b):
                    row = [board_cell(f["name"], f["core"], f["clock_hz"] / 1e6), short(c["name"], name)]
                    if r.get("not_tested"):
                        what = crypto_tables.NOT_MEASURED if r.get("not_measured") else crypto_tables.NOT_TESTED
                        body.append(row + [what] + [DASH] * (len(head) - 3))
                        continue
                    on = r["cycles"]["on"]
                    row += [crypto_tables.kat_text(r["kat"])] + [rtext((r.get(t["cpb"]) or {}).get(x), F1) for t in tabs for x in ("on", "off")]
                    row += ([crypto_tables.IN_CALL if c.get("key_setup") is False else rtext(on.get("setup"))] if setup else []) + [rtext(on.get(op)) for _, op in at64]
                    row += [btext(r[k]) for k in ("flash_bytes", "ram_bytes", "ctx_bytes")]
                    body.append(row + [str(r["stack_bytes"]) if "stack_bytes" in r else crypto_tables.NOT_MEASURED, record(r["record"])])
        opts = lambda c: "built with " + ", ".join(f"<code>{e(o)}</code>" for o in c["options"]) if c["options"] else None
        jobs.append({"what": p["name"], "name": p["name"], "lead": lead, "tables": [(None, head, body)], "built": built(mine, name, opts),
                     "compare": f"compare-crypto.html#prim={p['id']}", "method": "method-crypto.html" + ("#" + kindgen.slug(p["name"]) if p.get("tables") else ""),
                     "said": [c["documented_timing"] for c in mine if c.get("documented_timing")]})
    return jobs


PARTS = {"rb": rb, "crc": crc, "pools": pools, "timers": timers, "protobuf": protobuf, "crypto": crypto}
CONFIGS = {"crc": ("configurations", "adapter"), "pools": ("configurations", "adapter"), "timers": ("configs", "adapter"),
           "protobuf": ("configs", "adapter"), "crypto": ("configs", "id")}
SECURITY = "They are not a review of a library's security, and not a recommendation to use it."   # as the comparison says it
NO_TIMING = "This series does not measure whether the time taken depends on the data or the key; the library's own words:"


def library_name(by_kind):
    """the library's name from its configurations': in one kind the library's name as the kind's data gives it (its
    owner's left out), else the words they all begin with"""
    names = [bare(c["name"]) for cs in by_kind.values() for c in cs]
    if len(by_kind) == 1:
        (kind, cs), = by_kind.items()
        if kind in ("crypto", "rb"):
            return cs[0]["library_name" if kind == "crypto" else "library"]
        if kind in ("crc", "pools"):
            return cs[0]["library"].split("/")[-1]
        if kind == "protobuf":
            return names[0].split()[0]
        return common([x.split(",")[0] for x in names])
    return common(names) or names[0]


def tested(cs, kind):
    """the version tested and our tools' version, of a kind's configurations"""
    v = sorted({c["version"] if c.get("version") else (c["name"].split(" (")[0].split()[-1] if kind == "protobuf" else "") for c in cs} - {""})
    t = sorted({tools_version.shown(c["tools"]) for c in cs if c.get("tools")})
    return v, (f"version tested: {join(v)}" if v else "") + (f" · our {join(t)}" if t else "")


def languages(cs):
    """the languages, from the data or from the end of the configurations' names"""
    return sorted({c.get("lang") or re.search(r" \(([^(),]*)[^()]*\)$", c["name"])[1] for c in cs})


def licence(cs):
    return sorted({c.get("licence_short") or c.get("licence") for c in cs if c.get("licence_short") or c.get("licence")})


def cell(x, repo):
    if isinstance(x, tuple):
        return f"<td>{x[1]}</td>" if x[0] == "html" else f'<td><a href="{e(repo + "/" + x[1])}">{x[2]}</a></td>'
    return f"<td>{e(x)}</td>"


def table(head, rows, repo):
    def one(rs):
        return ('<div class="tw"><table><thead><tr>' + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr></thead><tbody>"
                + "".join("<tr>" + "".join(cell(x, repo) for x in r) + "</tr>" for r in rs) + "</tbody></table></div>")
    if len(rows) <= LONG or head[0] != "Board":
        return one(rows)
    out, boards = [], list(dict.fromkeys(r[0] for r in rows))
    for b in boards:
        rs = [r for r in rows if r[0] == b]
        out.append(f'<details><summary><strong>{e(b[2])}</strong>: {len(rs)} rows</summary>{one(rs)}</details>')
    return "".join(out)


def sections(kind, jobs, name, page, repo, level=2):
    """the html of a kind's jobs; page: its registry entry"""
    out = []
    for j in jobs:
        out.append(f'<h{level} id="{kindgen.slug(j["name"])}">{e(j["name"])}</h{level}>')
        if j.get("intro"):
            out.append(f"<p>{e(j['intro'])}</p>")
        if j["lead"]:
            out.append("<ul>" + "".join(f"<li><strong>{e(short(c['name'], name))}</strong>: {e(a)}{e(t)}</li>" for c, a, t in j["lead"]) + "</ul>")
        out.append(f'<p>Side by side with the other libraries: <a href="{e(j.get("compare") or page["compare"])}">the comparison</a>. All the numbers: '
                   f'<a href="{e(page["results"])}">the results</a>. How it is measured: <a href="{e(j.get("method") or page["method"])}">the method</a>.</p>')
        for title, head, rows in j["tables"]:
            if rows:
                out.append((f"<h{level + 1}>{e(title)}</h{level + 1}>" if title else "") + table(head, rows, repo))
        out += [f"<p>{e(x)}</p>" for x in j.get("after") or []]
        if j["built"]:
            out.append(f"<h{level + 1}>What was built and timed</h{level + 1}><ul>" + "".join(f"<li>{x}</li>" for x in j["built"]) + "</ul>")
    said = {json.dumps(q): q for j in jobs for q in j.get("said") or []}   # the same words in two jobs once
    if said:
        out.append(f"<h{level}>What the library says about its timing</h{level}><p>{e(NO_TIMING)}</p>"
                   + "".join(f"<p>“{e(q['quote'])}” <span class=\"sub\">({e(q['where'])})</span></p>" for q in said.values()))
    return "".join(out)


def findings(root, lib, kinds, published):
    """the published findings of a library's units in the kinds (verify/findings/register.tsv, a unit as rb/lwrb): what was found, where, and what came
    of it, each with a link to its page"""
    items, mine = [], {"/".join(p.split(os.sep)[-3:-1]) for k in kinds for p in glob.glob(os.path.join(root, "libs", lib, k, "*/unit.tsv"))}
    with open(os.path.join(root, "verify/findings/register.tsv"), encoding="utf-8") as f:
        lines = [x.rstrip("\n").split("\t") for x in f if x.strip() and not x.startswith("#")]
    for r in (dict(zip(lines[0], x)) for x in lines[1:]):
        if r["unit"] in mine and r["id"] in published:
            came = f"{r['state']} in {r['fixed_in']}" if r["fixed_in"] not in ("", "-") else r["state"]
            items.append(f'<li>{e(r["what"][0].upper() + r["what"][1:] if r["what"].split()[0].isalpha() else r["what"])}. Found at {e(r["found_at"])}, reported {e(r["reported"])}; {e(came)}. '
                         f'<a href="finding-{e(r["id"])}.html">The finding</a>.</li>')
    return f'<h2 id="findings">Findings</h2><ul>{"".join(items)}</ul>' if items else ""


def describe(name, versions, what, configs, boards):
    """the page's description for search engines"""
    v = f" {versions[0]}" if len(versions) == 1 and len(versions[0]) < 20 else ""
    return (f"{name}{v} measured on {'six Cortex-M boards' if boards == 6 else '1 Cortex-M board' if boards == 1 else f'{boards} Cortex-M boards'}: {join(what)}, {configs} configuration{'' if configs == 1 else 's'}: "
            "cycles, flash and RAM, each number with its record.")


def pages(root, repo, cap, published=()):
    """{file name: (title, body, description, its kinds)} of every library; cap: the pages of
    site/capability_pages.py, whose library pages get their numbers and their other kinds' sections; published: the findings with a page"""
    reg = {k["unit_kind"]: k for k in kinds_registry.KINDS}
    data = {k: json.load(open(os.path.join(root, "site", v["data"]), encoding="utf-8")) for k, v in reg.items()}
    with open(os.path.join(root, "site/data/row-library.json"), encoding="utf-8") as f:
        rowlib = json.load(f)
    rbs = {}   # library directory: [(the ring buffers' name of a library, its configurations)]
    for lib_name, confs in capability_pages.groups(data["rb"]["libs"]):
        rbs.setdefault(rowlib["rb"].get(confs[0]["name"]) or rowlib["rb"].get(confs[0]["record_name"]), []).append((lib_name, confs))
    out = {}
    for lib, kinds in units(root).items():
        others = {}
        for k in reg:
            if k in kinds and k != "rb":
                key, ident = CONFIGS[k]
                cs = [c for c in data[k][key] if c[ident] in kinds[k][1]]
                if cs:
                    others[k] = cs
        for i, (rb_name, confs) in enumerate(rbs.get(lib) or [(None, None)]):
            by = dict(({"rb": confs} if confs else {}), **(others if i == 0 else {}))
            if not by:
                continue
            name = library_name(by)
            jobs = {k: PARTS[k](data[k], cs, name) for k, cs in by.items()}
            what = [j["what"] for js in jobs.values() for j in js]
            if name.casefold() in (w.casefold() for w in what):   # a library named as its kind: "crc (Rust)"
                name += f" ({join(languages(next(iter(by.values()))))})"
            # the configurations measured: a ring buffer one without speed or size has no numbers here
            n = sum(len(cs) if k != "rb" else sum(any(v["test"] in ("speed", "size") for v in l["results"].values()) for l in cs) for k, cs in by.items())
            seen = {r[0][2] for js in jobs.values() for j in js for _, h, rs in j["tables"] if h[0] == "Board" for r in rs}
            title = f"{name} on Cortex-M: {join(what)}"
            head = f"<h1>{e(name)}: {e(join(what))} on Cortex-M</h1>"
            parts = [(j["what"], "ring-buffer" if k == "rb" else kindgen.slug(j["name"])) for k, js in jobs.items() for j in js]
            here = "<p>On this page: " + " · ".join(f'<a href="#{a}">{e(w)}</a>' for w, a in parts) + "</p>" if len(parts) > 1 else ""
            found = findings(root, lib, by, published)
            rest = []
            for k, cs in by.items():
                if k == "rb":
                    continue
                url = kinds[k][0]
                lic = licence(cs)
                line = " · ".join(filter(None, [f'<a href="{e(url)}">{e(url)}</a>', e(join(languages(cs))),
                                               e(join(lic)) if lic else "", e(tested(cs, k)[1])]))
                security = (f'<p>These results say whether each implementation gives the published answers, and what it costs in cycles and bytes on these '
                            f'boards. {SECURITY}</p>' if k == "crypto" else "")
                body = sections(k, jobs[k], name, reg[k], repo)
                if len(by) == 1:   # the line on the library stands under the page's heading, else in its kind's section
                    rest.append(f"<p>{line}</p>{here}{security}{body}")
                else:
                    rest.append(body.replace("</h2>", f"</h2><p>{line}</p>{security}", 1))
            if confs:   # the ring buffers' page of the library, its heading and its numbers put in
                old = capability_pages.slug(rb_name)
                b = cap[old][1]
                b = b[b.index("</h1>") + len("</h1>"):]
                cut, addr = b.index("<h2>"), b.index("</p>") + len("</p>")
                docs = b[cut:]
                if here:   # beside other kinds the ring buffers have a heading of their own, their parts below it
                    docs = re.sub(r"<(/?)h([23])>", lambda m: f"<{m[1]}h{int(m[2]) + 1}>", docs)
                    b = (b[:addr] + here + '<h2 id="ring-buffer">Ring buffer</h2>' + b[addr:cut]
                         + sections("rb", jobs["rb"], name, reg["rb"], repo, 3) + docs)
                else:
                    b = b[:cut] + sections("rb", jobs["rb"], name, reg["rb"], repo) + docs
                out[old] = (title, head + b + "".join(rest) + found, describe(name, [], what, n, len(seen)), tuple(by))
            else:
                v = sorted({x for k, cs in by.items() for x in tested(cs, k)[0]})
                out[f"lib-{lib}.html"] = (title, head + (here if len(by) > 1 else "") + "".join(rest) + found, describe(name, v, what, n, len(seen)), tuple(by))
    return out


def links(all_pages, root, kind):
    """the line on a kind's results page: the pages of its libraries, by name"""
    found = sorted(((t.split(" on Cortex-M: ")[0], f) for f, (t, _, _, kinds) in all_pages.items() if kind in kinds), key=lambda x: x[0].casefold())
    return '<p id="library-pages">Library pages: ' + ", ".join(f'<a href="{e(f)}">{e(n)}</a>' for n, f in found) + ".</p>"
