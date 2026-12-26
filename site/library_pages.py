"""One page per library (lib-<name>.html): what was measured of it, in every kind it has a part in, for a reader who
comes from a search with the library's name.

Written by site/build.py from the kinds' data files (site/kinds.json "data") and the units of the tree (libs/<library>/
<kind>/<unit>/unit.tsv: the library's address, its configurations and whether they are shown). Nothing here is written
for a single library: one that is taken out of the release has no unit in the tree and no row in the data, so it has no
page. Nor does it name a kind: a kind brings its own part, by its entry in site/kinds.json:
  "library_page": {"module": ..., "configs": the key of its configurations in its data, "id": a configuration's id there}
The module (site/<module>.py) has
  library_part(D, configurations, the library's name) -> [job]   a job: what (for the title), name (its heading), lead
      (a sentence per configuration), tables [(title, head, rows)], built (notes), and where it has them intro, after,
      compare, method, said (the library's words on its timing)
and, where the kind needs them, library_name(configurations), library_version(configuration), LIBRARY_NOTE and
LIBRARY_TIMING (sentences), and LIBRARY_HEADING, the mark of a kind that writes pages of its libraries itself
(site/build.py hands them in): they keep their addresses and get their numbers and the library's other kinds. A kind
without "library_page" gets no part, and the build says so. The boards stand in the pages' order and the configurations
in the data's."""
import glob
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kindgen            # noqa: E402
import kinds_registry     # noqa: E402
import tools_version      # noqa: E402
from library_parts import e, join, short   # noqa: E402  (what the kinds' parts are written with)

LONG = 30   # a table with more rows than this is folded, a fold per board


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


def addresses():
    """{library directory: (its page, its name or "")}: the addresses that do not follow from the directory's name, kept
    whatever kinds the library is shown in (site/library-addresses.tsv)"""
    rows = (x.rstrip("\n").split("\t") for x in open(os.path.join(HERE, "library-addresses.tsv"), encoding="utf-8") if not x.startswith("#"))
    return {lib: (page, "" if name == "-" else name) for lib, page, name in rows}


def facts():
    """{library directory: a plain fact about its repository, as HTML} (site/library-facts.tsv)"""
    rows = (x.rstrip("\n").split("\t") for x in open(os.path.join(HERE, "library-facts.tsv"), encoding="utf-8") if not x.startswith("#"))
    return {lib: fact for lib, fact in rows}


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


def library_name(by_kind, mods):
    """the library's name from its configurations': in one kind the library's name as the kind gives it (its owner's
    left out), else the words they all begin with"""
    names = [bare(c["name"]) for cs in by_kind.values() for c in cs]
    if len(by_kind) == 1:
        (kind, cs), = by_kind.items()
        if hasattr(mods[kind], "library_name"):
            return mods[kind].library_name(cs)
        if cs[0].get("library_name"):
            return cs[0]["library_name"]
        return common([x.split(",")[0] for x in names])
    return common(names) or names[0]


def languages(cs):
    """the languages, from the data or from the end of the configurations' names"""
    return sorted({c.get("lang") or re.search(r" \(([^(),]*)[^()]*\)$", c["name"])[1] for c in cs})


def tested(cs, mod):
    """the version tested and our tools' version, of a kind's configurations"""
    of = getattr(mod, "library_version", lambda c: "")
    v = sorted({c.get("version") or of(c) for c in cs} - {""})
    t = sorted({tools_version.shown(c["tools"]) for c in cs if c.get("tools")})
    return v, " · ".join(([f"version tested: {join(v)}"] if v else []) + ([f"our {join(t)}"] if t else []))


def licence(cs):
    return sorted({c.get("licence_short") or c.get("licence") for c in cs if c.get("licence_short") or c.get("licence")})


# ---- the page ----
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


def sections(mod, jobs, name, page, repo, level=2):
    """the html of a kind's jobs; mod: its module, page: its registry entry"""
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
        out.append(f"<h{level}>What the library says about its timing</h{level}><p>{e(mod.LIBRARY_TIMING)}</p>"
                   + "".join(f"<p>“{e(q['quote'])}” <span class=\"sub\">({e(q['where'])})</span></p>" for q in said.values()))
    return "".join(out)


def findings(root, lib, kinds, published):
    """the published findings of a library's units in the kinds (verify/findings/register.tsv, a unit as kind/unit): what
    was found, where, and what came of it, each with a link to its page"""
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


def parts(root):
    """the kinds with a part: {unit kind: (its registry entry, its module, its data)}, and those without one"""
    out, without = {}, []
    for k in kinds_registry.KINDS:
        if not k.get("library_page"):
            without.append(k["name"])
            continue
        with open(os.path.join(root, "site", k["data"]), encoding="utf-8") as f:
            out[k["unit_kind"]] = (k, importlib.import_module(k["library_page"]["module"]), json.load(f))
    return out, without


def pages(root, repo, written, published=()):
    """{file name: (title, body, description, {its kind: the keys of its rows there})} of every library; written:
    {library's name in its kind: (file name, body)} of the kind that writes pages itself (LIBRARY_HEADING); published:
    the findings with a page"""
    kinds, without = parts(root)
    for name in without:
        print(f"no library pages for the kind {name}: no \"library_page\" in site/kinds.json")
    mods = {k: m for k, (_, m, _) in kinds.items()}
    base = next((k for k, m in mods.items() if hasattr(m, "LIBRARY_HEADING")), None)
    with open(os.path.join(root, "site/data/row-library.json"), encoding="utf-8") as f:
        rowlib = json.load(f)
    own = {}   # library directory: [(its name in the kind that writes pages itself, its configurations)]
    if base:
        by_name = {}
        for c in kinds[base][2][kinds[base][0]["library_page"]["configs"]]:
            by_name.setdefault(c["library"], []).append(c)
        for lib_name, cs in sorted(by_name.items(), key=lambda kv: kv[0].lower()):
            own.setdefault(rowlib[base].get(cs[0]["name"]) or rowlib[base].get(cs[0]["record_name"]), []).append((lib_name, cs))
    out = {}
    fixed, said = addresses(), facts()
    for lib, there in units(root).items():
        others = {}
        for k, (entry, _, D) in kinds.items():
            if k in there and k != base:
                cs = [c for c in D[entry["library_page"]["configs"]] if c[entry["library_page"]["id"]] in there[k][1]]
                if cs:
                    others[k] = cs
        for i, (own_name, confs) in enumerate(own.get(lib) or [(None, None)]):
            by = dict(({base: confs} if confs else {}), **(others if i == 0 else {}))
            if not by:
                continue
            page, given = fixed.get(lib, (f"lib-{lib}.html", ""))
            name = given if given and not confs else library_name(by, mods)
            jobs = {k: mods[k].library_part(kinds[k][2], cs, name) for k, cs in by.items()}
            what = [j["what"] for js in jobs.values() for j in js]
            if name.casefold() in (w.casefold() for w in what):   # a library named as its kind: "crc (Rust)"
                name += f" ({join(languages(next(iter(by.values()))))})"
            # the configurations measured: one of the kind with pages of its own may have no numbers here
            n = sum(len(cs) if k != base else sum(any(v["test"] in ("speed", "size") for v in l["results"].values()) for l in cs) for k, cs in by.items())
            # the kinds, each with the keys its comparison's rows carry (data-lib) for this library
            keys = {k: sorted({c.get("library") or c["name"] for c in cs}) for k, cs in by.items()}
            langs = {k: join(languages(cs)) for k, cs in by.items()}
            seen = {r[0][2] for js in jobs.values() for j in js for _, h, rs in j["tables"] if h[0] == "Board" for r in rs}
            title = f"{name} on Cortex-M: {join(what)}"
            head = f"<h1>{e(name)}: {e(join(what))} on Cortex-M</h1>"
            heading = mods[base].LIBRARY_HEADING if base else ""
            spots = [(j["what"], kindgen.slug(heading if k == base else j["name"])) for k, js in jobs.items() for j in js]
            here = "<p>On this page: " + " · ".join(f'<a href="#{a}">{e(w)}</a>' for w, a in spots) + "</p>" if len(spots) > 1 else ""
            found = findings(root, lib, by, published)
            rest = []
            for k, cs in by.items():
                if k == base:
                    continue
                url, lic, say = there[k][0], licence(cs), getattr(mods[k], "LIBRARY_NOTE", "")
                line = " · ".join(filter(None, [f'<a href="{e(url)}">{e(url)}</a>', e(join(languages(cs))),
                                               e(join(lic)) if lic else "", e(tested(cs, mods[k])[1])]))
                say = (f"<p>{said[lib]}</p>" if lib in said else "") + (f"<p>{say}</p>" if say else "")
                body = sections(mods[k], jobs[k], name, kinds[k][0], repo)
                if len(by) == 1:   # the line on the library stands under the page's heading, else in its kind's section
                    rest.append(f"<p>{line}</p>{here}{say}{body}")
                else:
                    rest.append(body.replace("</h2>", f"</h2><p>{line}</p>{say}", 1))
            if confs:   # the page the kind wrote of the library, its heading and its numbers put in
                file, b = written[own_name]
                b = b[b.index("</h1>") + len("</h1>"):]
                cut, addr = b.index("<h2>"), b.index("</p>") + len("</p>")
                docs = b[cut:]
                if here:   # beside other kinds the kind has a heading of its own, its parts below it
                    docs = re.sub(r"<(/?)h([23])>", lambda m: f"<{m[1]}h{int(m[2]) + 1}>", docs)
                    b = (b[:addr] + here + f'<h2 id="{kindgen.slug(heading)}">{e(heading)}</h2>' + b[addr:cut]
                         + sections(mods[base], jobs[base], name, kinds[base][0], repo, 3) + docs)
                else:
                    b = b[:cut] + sections(mods[base], jobs[base], name, kinds[base][0], repo) + docs
                out[file] = (title, head + b + "".join(rest) + found, describe(name, [], what, n, len(seen)), keys, langs)
            else:
                v = sorted({x for k, cs in by.items() for x in tested(cs, mods[k])[0]})
                out[page] = (title, head + (here if len(by) > 1 else "") + "".join(rest) + found, describe(name, v, what, n, len(seen)), keys, langs)
    return out


def row_pages(all_pages, kind):
    """{a row's key in the kind's comparison: its library's page}, for site/compare-core.js"""
    return {key: f for f, (_, _, _, kinds, _) in sorted(all_pages.items()) for key in kinds.get(kind, ())}


def named(all_pages, kind):
    """the pages of a kind's libraries, by name: [(name, page, the languages of its configurations of the kind)]"""
    return sorted(((t.split(" on Cortex-M: ")[0], f, langs[kind]) for f, (t, _, _, kinds, langs) in all_pages.items() if kind in kinds), key=lambda x: x[0].casefold())


def links(all_pages, kind):
    """the line on a kind's results page: the pages of its libraries; "" where it has none"""
    found = named(all_pages, kind)
    return '<p id="library-pages">Library pages: ' + ", ".join(f'<a href="{e(f)}">{e(n)}</a>' for n, f, _ in found) + ".</p>" if found else ""


def compared(all_pages, kind):
    """the part under a kind's comparison table that names its libraries in the page's own text, each with its language: the
    table is filled in by a script"""
    one = lambda n, f, lang: f'<a href="{e(f)}">{e(n)}</a>' + ("" if n.endswith(f"({lang})") else f" ({e(lang)})")
    return '\n<h2 id="libraries">The libraries compared here</h2>\n<p>' + ", ".join(one(*x) for x in named(all_pages, kind)) + ".</p>"
