#!/usr/bin/env python3
"""The cryptographic primitives' results page, site/content/results-crypto.md: its tables written from the data
(site/crypto_data.py) between the page's markers; the page's text outside them is hand-written. Per job (primitive) and
board: a table with cache on and one with cache off, a row per configuration the use files declare for the board (one
without results: "supported, not tested"); then the known answers on the host. A row's numbers are the data's, its link
the record. Usage: python3 -I site/crypto_tables.py [--write|--check PAGE]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import kindgen   # noqa: E402  (the results page's writer: site/kindgen.py)
import library_parts as P   # noqa: E402  (the library pages' sentences and cells)
import crypto_data   # noqa: E402

PAGE = "site/content/results-crypto.md"
MARK_A, MARK_B = "<!-- table:crypto -->\n", "<!-- /table:crypto -->"
METHOD = "site/content/method-crypto.md"
MARK_TA, MARK_TB = "<!-- table:crypto-timing -->\n", "<!-- /table:crypto-timing -->"
NOT_TESTED = "supported, not tested"
NOT_MEASURED = "not measured"   # a size result without a stack figure (never 0; the method page says when), and a board
#   that a configuration is not measured on though it could run there (its note says why)
# the columns of the timed operations, by op
OP_HEAD = {"one:0": "0 B", "one:64": "64 B", "one:1024": "1024 B", "one:4096": "4096 B",
           "stream:4096/64": "4096 B in 64-byte pieces", "stream:4096/1": "4096 B in 1-byte pieces"}

# the words for what a row of a job with a table per direction says beside its numbers (site/compare-crypto.js and
# mcp-server/cryptotools.py have the same)
IN_CALL = "in each call"   # no key setup of its own: seal and open contain it
NOT_BUILT = "not in this build"   # a key length the library has and the configuration as built has not
NOT_TIMED = "not timed"
NOT_TIMED_NOTE = "not timed: one call may take more than 4,294,967,295 cycles, the most our program counts"
TIMED_IN = {"in-place": "in place", "separate": "separate buffers"}
TAG_BY = {"library": "the library", "library-call": "the library, in a call of its own", "adapter": "our adapter"}


def refused_text(r, c):
    """what a refused tag left in the output on the board, and whether the library documents it (a documented one that
    was not seen is a failed known answer, never shown)"""
    seen = (r["kat"] or {}).get("refused_output")
    if not seen:
        return "–"
    return seen + (", as documented" if c.get("after_refusal") == seen else
                   "; documented as undefined" if c.get("after_refusal") == "undefined" else "; the library does not say")


def cycles_text(r, c, op, cache):
    """the cell of a timed operation"""
    if "256" in op and c.get("key_lens") and 32 not in c["key_lens"]:
        return NOT_BUILT if c.get("keys_limited") else "–"
    if op.startswith("setup") and c.get("key_setup") is False:
        return IN_CALL
    if op in (r.get("not_timed") or {}).get(cache, []):
        return NOT_TIMED
    return kindgen.rtext(((r["cycles"] or {}).get(cache) or {}).get(op))


def c_note(c):
    """the note at a library whose code uses C in a way the C standard does not define, every answer right (never
    counted against its known answers: the method page); one sentence for the places that have the same words"""
    at = {}
    for x in (c.get("host_kat") or {}).get("not_defined_by_c") or []:
        at.setdefault((x["what"], x.get("compiler")), []).append(f"{x['file']}:{', '.join(str(n) for n in x['lines'])}")
    return " ".join(f"Its code {what} ({'; '.join(places)}), which the C standard does not "
                    "define. Every answer was right in all our builds" + (f", and {compiler}." if compiler else ".")
                    for (what, compiler), places in at.items())


def placed(n):
    """a note of a use file with its place, a web address as a link"""
    w = n["where"]
    return f"{n['text']} ({f'[{w[8:]}]({w})' if w.startswith('https://') else w})"


def built_block(cs):
    """what was built and timed, of a job's configurations: a library's notes that all of its configurations have once,
    then each configuration's own, its build's note first. The use files do not say which words are the library's own,
    so none is in quotation marks and each has its place"""
    out, libs = [], {}
    for c in cs:
        libs.setdefault(c["library_name"], []).append(c)
    for lib, mine in libs.items():
        notes = [([c["build_note"]] if c.get("build_note") else []) + c["notes"] for c in mine]
        shared = [n for n in notes[0] if all(n in x for x in notes)] if len(mine) > 1 else []
        lines = [f"    - {placed(n)}\n" for n in shared]
        if shared:
            lines.insert(0, f"- {lib}, every configuration:\n")
        for c, x in zip(mine, notes):
            own = [n for n in x if n not in shared]
            if own:
                lines += [f"- {c['name']}:\n"] + [f"    - {placed(n)}\n" for n in own]
        out += lines
    return "### What was built and timed\n\nFrom each configuration's own file, each note with the place it comes from. Where a note gives a size or a speed, that is the library's own statement; what we measured is in the tables above.\n\n" + "".join(out) + "\n" if out else ""


def tables_of(D, prim):
    """the tables of a job: one, or one per direction (site/crypto_data.py TABLES)"""
    p = next(p for p in D["primitives"] if p["id"] == prim)
    return p.get("tables") or [{"id": None, "name": None, "cpb": crypto_data.CPB, "ops": [[op, OP_HEAD[op]] for op in D["ops"]]}]


def kat_text(k):
    """known answers as the tables write them: "passed of vectors", "–" for none"""
    if not k:
        return "–"
    return f"{sum(s['passed'] for s in k['sets'])} of {sum(s['vectors'] for s in k['sets'])}"


def table(D, rows, cache, names, page_dir, tab):
    cpb = crypto_data.CPB_SHOWN
    by = {c["id"]: c for c in D["configs"]}
    stream = any("stream_bytes" in r for r in rows)
    th = kindgen.tools_head(crypto_data.KIND, rows[0]["config"])
    head = (["Configuration"] + ([th[0].strip(" |")] if th[0] else []) + ["Known answers"]
            + (["Cycles per byte"] if cpb else []) + [h[0].upper() + h[1:] for _, h in tab["ops"]]
            + (["Timed in"] if tab["id"] else []) + (["AES tables"] if tab.get("aes_tables") else []) + (["Tag compared by", "Output after a refused tag"] if tab["id"] == "open" else [])
            + ["Flash bytes", "RAM bytes", "Context bytes"] + (["Streamed context bytes"] if stream else []))
    if any("stack_bytes" in r for r in rows):
        head.append("Stack bytes")
    out = ["| " + " | ".join(head) + " |\n", "|" + "---|" * len(head) + "\n"]
    for r in rows:
        link = (f"[{names[r['config']]}]({os.path.relpath(os.path.join(ROOT, r['record']), page_dir)})"
                if r["record"] else names[r["config"]])
        cells = [link] + ([kindgen.tools_md(crypto_data.KIND, r["config"]).strip(" |")] if th[0] else [])
        if r.get("not_tested") == list(crypto_data.TESTS):
            cells += [NOT_MEASURED if r.get("not_measured") else NOT_TESTED] + ["–"] * (len(head) - len(cells) - 1)
        else:
            cells.append(kat_text(r["kat"]))
            if cpb:
                cells.append(kindgen.rtext((r.get(tab["cpb"]) or {}).get(cache), kindgen.F1))
            c = by[r["config"]]
            cells += [cycles_text(r, c, op, cache) for op, _ in tab["ops"]]
            if tab["id"]:
                cells.append(TIMED_IN.get(r.get("timed_buffers"), "–"))
            if tab.get("aes_tables"):
                cells.append(c["aead"]["tables"]["text"])
            if tab["id"] == "open":
                cells += [TAG_BY.get(c.get("tag_check"), "–"), refused_text(r, c)]
            sized = "size" not in (r.get("not_tested") or [])
            cells += [kindgen.btext(r[k]) if sized else "–" for k in ("flash_bytes", "ram_bytes", "ctx_bytes")]
            if stream:
                cells.append(str(r["stream_bytes"]) if "stream_bytes" in r else "–")
            if "Stack bytes" in head:
                cells.append(str(r["stack_bytes"]) if "stack_bytes" in r else NOT_MEASURED if sized else "–")
        out.append("| " + " | ".join(cells) + " |\n")
    if any(op in (r.get("not_timed") or {}).get(cache, []) for r in rows for op, _ in tab["ops"]):
        out.append(f"\n{NOT_TIMED_NOTE[0].upper() + NOT_TIMED_NOTE[1:]}.\n")
    return "".join(out)


def block(D, page_dir):
    names = {c["id"]: c["name"] for c in D["configs"]}
    prim = {c["id"]: c["primitive"] for c in D["configs"]}
    out = []
    for p in D["primitives"]:
        if not any(c["primitive"] == p["id"] for c in D["configs"]):
            continue
        out.append(f"## {p['name']}\n\n")
        for b in D["boards"]:
            rows = [r for r in D["rows"] if r["board"] == b and prim[r["config"]] == p["id"]]
            if not rows:
                continue
            f = D["facts"].get(b) or {}
            out.append(f"### {f.get('name', b)}\n\n")
            if f.get("core"):
                out.append(f"{f['core']}, {f['clock_hz'] / 1e6:g} MHz.\n\n")
            tabs = tables_of(D, p["id"])
            for cache in ("on", "off"):
                if cache == "off" and f.get("note_cache_off"):
                    out.append(f["note_cache_off"] + "\n\n")
                for t in tabs:
                    out.append((f"{t['name']}, cache {cache}" if t["name"] else f"Cache {cache}") + ":\n\n"
                               + table(D, rows, cache, names, page_dir, t) + "\n")
        hk = [c for c in D["configs"] if c["primitive"] == p["id"]]
        out.append(f"### Known answers on the host\n\n| Configuration | Sets | Known answers |\n|---|---|---|\n")
        for c in hk:
            k = c["host_kat"]
            sets = "; ".join(f"{s['name']} ({s['passed']} of {s['vectors']})" for s in k["sets"]) if k else c["host_known_answers"] or "none"
            out.append(f"| {c['name']} | {sets} | {kat_text(k)} |\n")
        left = {}   # a line per set, count and reason, the configurations after it
        for c in hk:
            for x in (c["host_kat"] or {}).get("not_taken") or []:
                left.setdefault((x["name"], x["vectors"], x["why"]), []).append(c["name"])
        if left:
            out.append("\nNot taken by the library, and so in no count:\n\n")
            out += [f"- {s}, {n} vector{'' if n == 1 else 's'}: {why}. {'; '.join(cs)}.\n" for (s, n, why), cs in sorted(left.items())]
        keys = {}
        for c in hk:
            if c.get("keys"):
                keys.setdefault(c["keys"], []).append(c["name"])
        if keys:
            out.append("\nKeys in the build:\n\n")
            out += [f"- {k}: {'; '.join(cs)}.\n" for k, cs in sorted(keys.items())]
        for c in hk:
            if c.get("host_other_code"):   # what the boards run is then checked by the boards' own known answers
                out.append(f"\nOn the host {c['name']} runs other code than on the boards: {c['host_other_code']}.\n")
            if c_note(c):
                out.append(f"\n{c['name']}: {c_note(c)}\n")
        out.append("\n")
        out.append(built_block(hk))
    return "".join(out)


def timing_block(D, job="sha256"):
    """the method page's table of each library's own words on timing, of one job, from the use files (one row per
    library; where its configurations have different words, a row per words, with their names), and under it the files and
    words searched for the libraries that say nothing"""
    out = ["| Library | Its own words | Where |\n", "|---|---|---|\n"]
    seen, searched = set(), []
    for c in sorted(D["configs"], key=lambda c: c["library_name"].lower()):
        if c["primitive"] != job or c["library_name"] in seen:
            continue
        seen.add(c["library_name"])
        t, s = c.get("documented_timing"), c.get("timing_searched")
        by = {}
        for x in D["configs"]:
            if (x["primitive"], x["library_name"]) == (job, c["library_name"]) and x.get("documented_timing"):
                q = x["documented_timing"]
                by.setdefault((q["quote"], q["where"], q.get("note")), []).append(x["name"])
        if len(by) > 1:
            out += [f"| {'; '.join(names)} | \"{q}\"" + (f" ({note})" if note else "") + f" | {where} |\n" for (q, where, note), names in by.items()]
            continue
        if t:
            words = f'"{t["quote"]}"' + (f" ({t['note']})" if t.get("note") else "")
            where = t["where"]
        elif s:
            prim = next(p["name"] for p in D["primitives"] if p["id"] == c["primitive"])
            words = f"nothing on {prim} found ({s['note']})" if s.get("note") else "nothing found"
            n = len(s["files"])
            where = f"{n} file{'' if n == 1 else 's'} searched, listed below"
            searched.append((c["library_name"], s))
        else:
            words, where = "nothing found", "not searched"
        out.append(f"| {c['library_name']} | {words} | {where} |\n")
    if searched:
        out.append("\nWhat was searched, in the version tested:\n\n")
        for name, s in searched:
            out.append(f"- {name}, {s['at']}, for {', '.join(chr(34) + w + chr(34) for w in s['words'])}: "
                       + ", ".join(f"`{f}`" for f in s["files"]) + "\n")
    return "".join(out)


def words_block(D, job):
    """the method page's table of what each library says of its nonces and tags (where the use files have it), of the tag, of the output after a refused one and of one buffer
    for input and output, and what our adapter does beside its calls inside the time (one row per library, its use
    file's words with their places; "nothing found" where the use file says that it says nothing)"""
    def said(k, x):   # the library's own words in quotation marks; ours (what the adapter adds, that nothing is said) without
        if not x:
            return "–"
        ours = k == "added" or x["text"].startswith("nothing is said")
        return (x["text"] if ours else f'"{x["text"]}"') + f" ({x['where']})"
    F = [("tag_check", "Who compares the tag"), ("after_refusal", "The output after a refused tag"),
         ("buffers", "One buffer for input and output"), ("added", "Beside the library's calls, inside the time")]
    mine = [c.get("aead") or {} for c in D["configs"] if c["primitive"] == job]
    if any("limits" in a for a in mine):
        F.insert(0, ("limits", "Nonce and tag"))
    out, seen = ["| Library | " + " | ".join(h for _, h in F) + " |\n", "|---|" + "---|" * len(F) + "\n"], set()
    for c in sorted(D["configs"], key=lambda c: (c["library_name"].lower(), not c.get("tag_check"))):   # a measured one's words first
        if c["primitive"] != job or c["library_name"] in seen:
            continue
        seen.add(c["library_name"])
        a = c.get("aead") or {}
        limits = "; ".join([said(k, a[k]) for k in ("limits", "limits_tag") if a.get(k)]
                           + [f"{a['limits_note']['text']} ({a['limits_note']['where']})" for _ in range(1) if a.get("limits_note")]) or "–"
        out.append(f"| {c['library_name']} | " + " | ".join(limits if k == "limits" else said(k, a.get(k)) for k, _ in F) + " |\n")
    return "".join(out)


def page_text(path=None):
    """[the page as it is, the page as this program writes it]: the results page's tables, or the method page's
    table of the libraries' own words on timing"""
    p = os.path.join(ROOT, path or PAGE)
    now = open(p).read()
    if (path or PAGE) == METHOD:
        D = crypto_data.build()
        new = kindgen.between(now, MARK_TA, MARK_TB, timing_block(D))
        for j in crypto_data.TABLES:   # a job with a table per direction has its two tables where the page has their markers
            for name, fn in (("timing", timing_block), ("words", words_block)):
                a, b = f"<!-- table:crypto-{name}-{j} -->\n", f"<!-- /table:crypto-{name}-{j} -->"
                if a in now:
                    new = kindgen.between(new, a, b, fn(D, j))
        return [now, new]
    return [now, kindgen.between(now, MARK_A, MARK_B, block(crypto_data.build(), os.path.dirname(p)))]


def answers(c, rs, facts):
    """the known answers of a configuration in a sentence: once where every board gives all of the same number"""
    per = [(facts[r["board"]]["name"], sum(s["passed"] for s in r["kat"]["sets"]), sum(s["vectors"] for s in r["kat"]["sets"])) for r in rs]
    h = [sum(s[k] for s in c["host_kat"]["sets"]) for k in ("passed", "vectors")] if c["host_kat"] else None
    if all(a == b and b == per[0][2] for _, a, b in per) and (not h or h[0] == h[1]):
        return (f"Every known answer given {P.on_boards(len(per)) if len(per) == 1 else f'on all {len(per)} boards measured' if len(per) < 6 else 'on all 6 boards'} "
                f"({P.num(per[0][2])}{' on each' if len(per) > 1 else ''})" + (f" and on the host ({P.num(h[1])})." if h else "."))
    return ("Known answers given: " + "; ".join(f"{b} {P.num(x)} of {P.num(y)}" for b, x, y in per) + (f"; the host {P.num(h[0])} of {P.num(h[1])}" if h else "") + ".")


def library_part(D, cs, name):
    """a library's part of the library pages (site/library_pages.py) from this kind's data: a job each, with its sentences and table"""
    jobs, verb = [], {"seal": " to seal", "open": " to open", None: ""}
    rows_of = lambda c, b: [r for r in D["rows"] if r["board"] == b and r["config"] == c["id"]]
    for p in D["primitives"]:
        mine = [c for c in cs if c["primitive"] == p["id"]]
        if not mine:
            continue
        tabs, lead, body = tables_of(D, p["id"]), [], []
        for c in mine:
            rs = [r for b in D["boards"] for r in rows_of(c, b) if not r.get("not_tested")]
            t = tabs[0]
            if not rs:
                lead.append((c, "", NOT_TESTED + "."))
                continue
            aes = t.get("aes_tables")
            v = P.over_boards([(D["facts"][r["board"]]["name"], (r.get(t["cpb"]) or {}).get("on")) for r in rs], "cycles per byte")
            lead.append((c, "", f"{v}{verb[t['id']]}{' with a 128-bit key and' if aes else ' with'} the cache on; " + P.join(filter(None, [P.nums([r["flash_bytes"] for r in rs], "bytes of flash"),
                                P.nums([r["ram_bytes"] for r in rs if r["ram_bytes"]], "bytes of RAM"), P.nums([r.get("stack_bytes") for r in rs], "bytes of stack")]))
                         + f" {P.on_boards(len(rs))}. {answers(c, rs, D['facts'])}"
                         + (f" Keys in this build: {c['keys']}. AES tables: {c['aead']['tables']['text']}." if aes else "")))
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
                    row = [P.board_cell(f["name"], f["core"], f["clock_hz"] / 1e6), P.short(c["name"], name)]
                    if r.get("not_tested"):
                        what = NOT_MEASURED if r.get("not_measured") else NOT_TESTED
                        body.append(row + [what] + [P.DASH] * (len(head) - 3))
                        continue
                    on = r["cycles"]["on"]
                    row += [kat_text(r["kat"])] + [P.rtext((r.get(t["cpb"]) or {}).get(x), P.F1) for t in tabs for x in ("on", "off")]
                    row += ([IN_CALL if c.get("key_setup") is False else P.rtext(on.get("setup"))] if setup else []) + [P.rtext(on.get(op)) for _, op in at64]
                    row += [P.btext(r[k]) for k in ("flash_bytes", "ram_bytes", "ctx_bytes")]
                    body.append(row + [str(r["stack_bytes"]) if "stack_bytes" in r else NOT_MEASURED, P.record(r["record"])])
        opts = lambda c: "built with " + ", ".join(f"<code>{P.e(o)}</code>" for o in c["options"]) if c["options"] else None
        jobs.append({"what": p["name"], "name": p["name"], "lead": lead, "tables": [(None, head, body)], "built": P.built(mine, name, opts),
                     "compare": f"compare-crypto.html#prim={p['id']}", "method": "method-crypto.html" + ("#" + kindgen.slug(p["name"]) if p.get("tables") else ""),
                     "said": [c["documented_timing"] for c in mine if c.get("documented_timing")]})
    return jobs


# what a library's page says before this kind's part, as the comparison says it
LIBRARY_NOTE = ("These results say whether each implementation gives the published answers, and what it costs in cycles and bytes on "
                "these boards. They are not a review of a library's security, and not a recommendation to use it.")
LIBRARY_TIMING = "This series does not measure whether the time taken depends on the data or the key; the library's own words:"


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] in (["--write"], ["--check"]):
        pg = a[1] if len(a) > 1 else PAGE
        sys.exit(kindgen.settle(os.path.join(ROOT, pg), *page_text(pg), a[0] == "--check",
                                f"python3 -I site/crypto_tables.py --write {pg}"))
    print(page_text()[1], end="")
