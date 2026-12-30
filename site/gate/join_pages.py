#!/usr/bin/env python3
"""Join the libraries' page fragments into the files the site's generators read (the site branch; step 2b of the
branch model). A release tree holds the released units only, so by default every unit directory there is joined;
--units FILE (one unit directory per line, libs/<lib>/<kind>/<unit>) joins only those (a tree that holds more, such
as the lab's).

Fragments, under libs/<lib>/<kind>/<unit>/page/:
  *.json        {"schema": "vl-page-frag/1", "file": <target>, "at": <key of the target's object or null>,
                 "entries": [[pos, key, value], ...]}: the unit's entries of <target>
  notes.md      items of RESULTS.md's "Notes per library", each after a line "<!-- vl-note <pos> <Nxx> -->"; in an
                item {version}, {pin} and {genmc} are the shown row's (the first configuration, by pos, whose
                libs-meta entry lists the note): its "version", its libs.lock pin (8 hex) and its "genmc"
  findings.tsv  "<pos>\t<line of verify/findings/register.tsv>"
  unit.json     {"schema": "vl-page-unit/1", "unit", "comparison": shown | off, "configurations"}: this clone's
                interim form of the unit's facts; the split's unit.tsv beside page/ (unit, kind, repository,
                configurations, comparison) is read first. The units off the comparison page give
                site/data/off-comparison.json, their configurations the rows' libraries (row-library.json)
The site's own part of each target is site/frag/<name of the target> (its comment, its other keys) and
site/frag/register-head.tsv. Entries are joined in pos order after the site's own keys; a key twice is an error.
Written in each file's own form, so that a join of today's fragments gives today's bytes:
  site/data/libs-meta.json      one entry per line ("  key: value", the value compact)
  site/data/capabilities.json   indent 1, no newline at the end
  site/data/contract-as.json, site/data/kind-findings.json   indent 1, a newline at the end
  verify/findings/register.tsv  the head, then the lines
  RESULTS.md                    the section "Notes per library": its summary line counted, its items
Every joined unit is first checked by lab/tools/model/check_page_frag.py (tools), as its library's own check does.
Usage: join_pages.py [--units FILE] [--check]   (from anywhere; --check writes nothing, exit 1 if a file differs)
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FRAG = os.path.join(ROOT, "site/frag")
FORM = {"site/data/libs-meta.json": "lines", "site/data/capabilities.json": "indent1-nonl",
        "site/data/contract-as.json": "indent1", "site/data/kind-findings.json": "indent1"}


def unit_dirs(listfile):
    if listfile:
        return [os.path.join(ROOT, l.strip()) for l in open(listfile, encoding="utf-8")
                if l.strip() and not l.startswith("#")]
    return sorted({os.path.dirname(p.rstrip("/")) for p in glob.glob(os.path.join(ROOT, "libs/*/*/*/page/"))}
                  | {os.path.dirname(p) for p in glob.glob(os.path.join(ROOT, "libs/*/*/*/unit.tsv"))})


def unit_facts(d):
    """The unit's facts: its unit.tsv (the split's: unit, kind, repository, configurations ";"-separated, comparison
    shown | off-comparison | -), else page/unit.json (this clone's interim form); None if neither is there."""
    p = os.path.join(d, "unit.tsv")
    if os.path.exists(p):
        rows = [l.rstrip("\n").split("\t") for l in open(p, encoding="utf-8") if l.strip() and not l.startswith("#")]
        if len(rows) != 1 or len(rows[0]) < 5:
            sys.exit(f"{os.path.relpath(p, ROOT)}: not one line of unit, kind, repository, configurations, comparison")
        f = rows[0]
        return {"unit": f[0], "configurations": [c.strip() for c in f[3].split(";") if c.strip() and c.strip() != "-"],
                "comparison": {"off-comparison": "off", "-": "-"}.get(f[4], "shown")}
    p = os.path.join(d, "page", "unit.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def render(target, obj):
    form = FORM[target]
    if form == "lines":
        items = list(obj.items())
        body = ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in items)
        return "{\n" + body + "\n}\n"
    text = json.dumps(obj, indent=1, ensure_ascii=False)
    return text if form == "indent1-nonl" else text + "\n"


def fill(note, text, entries):
    """{version}, {pin}, {genmc} in a note's text: the shown row's (the reviewer and the builder, 2026-12-15)"""
    if not re.search(r"\{(version|pin|genmc)\}", text):
        return text
    rows = sorted((pos, v) for (t, at), es in entries.items() if t == "site/data/libs-meta.json" and at is None
                  for pos, k, v, _ in es if isinstance(v, dict) and note in (v.get("notes") or []))
    if not rows:
        sys.exit(f"note {note}: a placeholder, but no configuration lists the note")
    m = rows[0][1]
    pins = {}
    lock = os.path.join(ROOT, "firmware/nrf5340-rb-bench/libs.lock")
    for l in open(lock, encoding="utf-8") if os.path.exists(lock) else []:
        f = l.split()
        if len(f) >= 3 and not l.startswith("#"):
            pins[f[0]] = f[2][:8]
    vals = {"version": m.get("version"), "genmc": m.get("genmc"), "pin": pins.get(m.get("lock"))}
    def one(x):
        if not vals[x.group(1)]:
            sys.exit(f"note {note}: no value for {{{x.group(1)}}}")
        return vals[x.group(1)]
    return re.sub(r"\{(version|pin|genmc)\}", one, text)


def twice(notes):
    """the note numbers that more than one note carries (each note needs its own number; a join keeps both, never one)"""
    seen = [n for _, n, _ in notes]
    return sorted({n for n in seen if seen.count(n) > 1}, key=lambda n: int(n[1:]))


def join(dirs):
    out, entries, notes, finds, off, row_lib = {}, {}, [], [], [], {}
    for d in dirs:
        for p in sorted(q for q in glob.glob(os.path.join(d, "page", "*.json")) if not q.endswith("/unit.json")):
            fr = json.load(open(p, encoding="utf-8"))
            if fr.get("schema") != "vl-page-frag/1" or fr.get("file") not in FORM:
                sys.exit(f"{os.path.relpath(p, ROOT)}: not a page fragment of a known file")
            for pos, k, v in fr["entries"]:
                entries.setdefault((fr["file"], fr["at"]), []).append((pos, k, v, os.path.relpath(p, ROOT)))
        p = os.path.join(d, "page", "notes.md")
        if os.path.exists(p):
            parts = re.split(r"^<!-- vl-note (\d{6}) (N\d+) -->\n", open(p, encoding="utf-8").read(), flags=re.M)
            if parts[0]:
                sys.exit(f"{os.path.relpath(p, ROOT)}: text before its first note")
            notes += [(parts[i], parts[i + 1], parts[i + 2]) for i in range(1, len(parts), 3)]
        u = unit_facts(d)
        if u:
            for c in u.get("configurations", []):
                row_lib.setdefault(u["unit"].split("/")[0], {})[c] = os.path.relpath(d, ROOT).split(os.sep)[1]
            if u.get("comparison") == "off":
                off += u["configurations"]
        p = os.path.join(d, "page", "findings.tsv")
        if os.path.exists(p):
            finds += [tuple(l.split("\t", 1)) for l in open(p, encoding="utf-8") if l.strip()]
    for target in FORM:
        base = json.load(open(os.path.join(FRAG, os.path.basename(target)), encoding="utf-8"))
        for (t, at), es in entries.items():
            if t != target:
                continue
            obj = base if at is None else base[at]
            for pos, k, v, src in sorted(es, key=lambda e: e[0]):
                if k in obj:
                    sys.exit(f"{src}: {k!r} twice in {target}")
                obj[k] = v
        out[target] = render(target, base)
    # each configuration's library, per kind (the unit's id before its "/"): the <lib> of the unit directory whose
    # unit.json lists it (its tools version is RELEASE's line of that library; site/tools_version.py)
    out["site/data/row-library.json"] = json.dumps(row_lib, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    # the configurations left out of the comparison page and its data (a unit's display fact "comparison": off)
    out["site/data/off-comparison.json"] = json.dumps(sorted(off), indent=1, ensure_ascii=False) + "\n"
    # the findings register
    out["verify/findings/register.tsv"] = (open(os.path.join(FRAG, "register-head.tsv"), encoding="utf-8").read()
                                           + "".join(l for _, l in sorted(finds)))
    # RESULTS.md: the notes section between its summary and </details>
    path = os.path.join(ROOT, "RESULTS.md")
    text = open(path, encoding="utf-8").read()
    if twice(notes):
        sys.exit(f"RESULTS.md: notes numbered twice: {', '.join(twice(notes))} (page/notes.md of the units; a number is never reused)")
    notes = [(pos, n, fill(n, b, entries)) for pos, n, b in notes]
    notes.sort(key=lambda x: int(x[1][1:]))   # by number: N1, N2, ... (the reviewer, 2026-12-16)
    nums = sorted(int(n[1:]) for _, n, _ in notes)
    gaps = [f"[N{i}]" for i in range(nums[0], nums[-1] + 1) if i not in nums] if nums else []
    summary = (f"<summary><strong>Notes per library</strong> [N{nums[0]}] to [N{nums[-1]}]"
               + (f" ({', '.join(gaps)} {'is' if len(gaps) == 1 else 'are'} not in use)" if gaps else "")
               + "</summary>") if nums else "<summary><strong>Notes per library</strong></summary>"
    new, k = re.subn(r'(^<details id="notes-per-library"[^>]*>\n)<summary>.*?</summary>\n\n.*?\n(^</details>)',
                     lambda m: m.group(1) + summary + "\n\n" + "".join(b for _, _, b in notes) + "\n" + m.group(2),
                     text, count=1, flags=re.S | re.M)
    if k != 1:
        sys.exit("RESULTS.md: no section \"Notes per library\"")
    out["RESULTS.md"] = new
    return out


def main():
    lf = sys.argv[sys.argv.index("--units") + 1] if "--units" in sys.argv else None
    dirs = unit_dirs(lf)
    # the rules of a unit's fragments, the same code each library's own check runs (tools: lab/tools/model)
    sys.path.insert(0, os.path.join(ROOT, "lab/tools/model"))
    from check_page_frag import check_unit, multicore_documented
    mc, bad_units = multicore_documented(ROOT), []
    for d in dirs:
        errors, _ = check_unit(d, mc)
        bad_units += [f"{os.path.relpath(d, ROOT)}: {e}" for e in errors]
    if bad_units:
        sys.exit("page fragments that break their rules (lab/tools/model/check_page_frag.py):\n  " + "\n  ".join(bad_units))
    out = join(dirs)
    bad = []
    for rel, text in out.items():
        p = os.path.join(ROOT, rel)
        if "--check" in sys.argv:
            if not os.path.exists(p) or open(p, encoding="utf-8").read() != text:
                bad.append(rel)
        else:
            open(p, "w", encoding="utf-8").write(text)
    print(f"{len(out)} files joined" + (f"; not as joined: {', '.join(bad)}" if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
