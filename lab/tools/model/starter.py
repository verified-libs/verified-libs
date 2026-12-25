#!/usr/bin/env python3
"""starter.py TREE KIND INPUT OUT: a new library's unit laid out for RUNBOOK 4.7 step 2 (tools-v1.21.32; the owner's yes
of 2026-12-21, through the reviewer): libs/<lib>/<kind>/<unit>/ under OUT (a checkout of the new branch, made from the
tools tip), from the kind's template TREE/kinds/<KIND>/starter.tsv and the library's facts in INPUT. What it lays is
what can be written without reading the library: the frag lines with their keys, the libs.lock line at the pin, the
lines naming the configurations, unit.tsv, use-read.tsv's header, an adapter stub with the kind's interface, and one
keyed comment line in the slot table's frag where the kind has a slot program (update.sh add's slot program writes the
real lines there; kinds.py slots takes its anchor from that key). No slot line, no ledger row, no record. What stays by
hand (the adapter's body, the claims, the use rows: what must be read from the library) the template lists, and this
prints it.

INPUT, one fact per line (tab-separated; "#" lines are comments):
  lib <name>           the library's name (the branch lib/<name>; [a-z0-9-])
  unit <name>          its unit (default: the library's name)
  title <words>        its name as the pages and comments write it
  url <repository>     pin <commit>      paths <the libs.lock paths, space-separated>
  inc <dir>            an include directory of the library (relative to its checkout; "." its top), 0 or more
  src <file> <obj>     a source file of the library the kind compiles, with its object name, 0 or more
  adapter <file>       the adapter's file; its suffix is the form (.c c, .cpp cpp, .rs rust)
  crate <name> <version>  a Rust library's crate (crates.io): the form is rust whatever the adapter's suffix (the
                       adapter is then the C side over the library's glue crate); pin is the .crate archive's sha256
  config <id> <field>... one per configuration: the adapter (the descriptor's "adapters" pattern) and the template's
                       "columns" fields

The template (kinds/<KIND>/starter.tsv), tab-separated:
  forms <form>...                  the forms it lays; refuse <form> <reason>: a form it refuses, and why
  columns <name>...                the fields of an INPUT config line after its adapter
  hand [<form>] <words>            what stays by hand (printed; with a form, for that form only)
  line PATH ANCHOR SCOPE FORM TEXT a frag line: PATH the tree path it joins into ("@lock": the descriptor's lock
                                   file), ANCHOR where its key sorts in PATH.tools: "after:R" (the key of the one line
                                   matching R), "before:R" (that key less one: after every library line keyed before
                                   that line), "END" (the key of the last line); R may be "R1 >> R2", the first line
                                   matching R2 after the one line matching R1. "-" for a file of the unit itself
                                   (unit.tsv, use-read.tsv: lines in order). SCOPE lib (once), srcs (once, when there
                                   are sources), cfg (per configuration), inc (per include directory), src (per source
                                   file). FORM "*" or a form (src: the source file's, by its suffix; else the
                                   adapter's). TEXT with {{name}} or {{name:<N}} (padded); "\\t" is a tab.
  file PATH FORM SOURCE            a whole file of the unit's files/ (PATH under files/), from kinds/<KIND>/SOURCE
Names: kind lib unit title url pin paths adapter form crate crateversion libid (the library's name with "_" for "-") ids (", ") idlist (";") shorts (" ") objs (" ") srcpaths (each
source as <lib>/<file>, " ") incpaths (each include directory as incpath, " "); cfg: id short (the id without
"adapter_") and the columns (a column given as "-" is empty); inc: inc incpath (<lib>/<inc>, or <lib> for "."); src:
src obj.

An anchor that is not in its .tools file (none, or more than one line) refuses, named: the template no longer fits the
tools. Exit 0 laid (the paths and the hand part printed), 2 refused."""
import os, re, sys

FORMS = {".c": "c", ".cpp": "cpp", ".rs": "rust"}
PH = re.compile(r"\{\{(\w+)(?::<(\d+))?\}\}")


def die(m):
    print(f"starter: {m}", file=sys.stderr)
    sys.exit(2)


def tsv(path):
    for n, ln in enumerate(open(path), 1):
        ln = ln.rstrip("\n")
        if ln.strip() and not ln.startswith("#"):
            yield n, ln.split("\t")


def descriptor(tree, kind):
    d = {}
    for _, f in tsv(os.path.join(tree, "kinds", kind, "update.tsv")):
        d.setdefault(f[0], []).append(f[1:])
    return d


def fill(text, v, where):
    def one(m):
        if m.group(1) not in v:
            die(f"{where}: {{{{{m.group(1)}}}}} is not a name the template may use here")
        s = str(v[m.group(1)])
        return s.ljust(int(m.group(2))) if m.group(2) else s
    return PH.sub(one, text).replace("\\t", "\t")


def tools_keys(tree, path):
    p = os.path.join(tree, path + ".tools")
    if not os.path.isfile(p):
        die(f"{path}: no {path}.tools in the tools tree")
    out = []
    for ln in open(p):
        k, _, t = ln.rstrip("\n").partition("\t")
        if not re.fullmatch(r"\d{6}", k):
            die(f"{path}.tools: a line without a six-digit key ({ln.strip()[:40]!r})")
        out.append((k, t))
    return out


def anchor_key(tree, path, anchor):
    lines = tools_keys(tree, path)
    keys = {k for k, _ in lines}
    if anchor == "END":
        return lines[-1][0]
    mode, _, r = anchor.partition(":")
    if mode not in ("after", "before") or not r:
        die(f"{path}: anchor {anchor!r}: after:R, before:R or END")
    r1, _, r2 = r.partition(" >> ")
    hit = [i for i, (_, t) in enumerate(lines) if re.search(r1, t)]
    if len(hit) != 1:
        die(f"{path}: anchor {anchor!r}: {len(hit)} lines of {path}.tools match {r1!r} (one wanted)")
    i = hit[0]
    if r2:
        nxt = [j for j in range(i + 1, len(lines)) if re.search(r2, lines[j][1])]
        if not nxt:
            die(f"{path}: anchor {anchor!r}: no line matching {r2!r} after it in {path}.tools")
        i = nxt[0]
    k = lines[i][0]
    if mode == "after":
        return k
    b = f"{int(k) - 1:06d}"
    if int(k) == 0 or b in keys:
        die(f"{path}: anchor {anchor!r}: the key before {k} is a line of {path}.tools itself")
    return b


def main(a):
    if len(a) != 4:
        sys.exit(__doc__)
    tree, kind, inp, out = a
    tdir = os.path.join(tree, "kinds", kind)
    tpl = os.path.join(tdir, "starter.tsv")
    if not os.path.isfile(tpl):
        die(f"kinds/{kind}/starter.tsv: the kind has no starter yet (RUNBOOK 4.7: its template comes with its next "
            f"candidate)")
    d = descriptor(tree, kind)
    forms, refuse, columns, hand, lines, files = [], {}, [], [], [], []
    for n, f in tsv(tpl):
        w = f"starter.tsv:{n}"
        if f[0] == "forms": forms = f[1].split()
        elif f[0] == "refuse": refuse[f[1]] = f[2]
        elif f[0] == "columns": columns = f[1].split()
        elif f[0] == "hand": hand.append((f[1], f[2]) if len(f) == 3 else ("*", f[1]))
        elif f[0] == "line" and len(f) == 6: lines.append((w, *f[1:]))
        elif f[0] == "file" and len(f) == 4: files.append((w, *f[1:]))
        else: die(f"{w}: not a template line ({f[0]})")
    # the library's facts
    v = {"kind": kind}
    inc, src, cfg = [], [], []
    for n, f in tsv(inp):
        w = f"{inp}:{n}"
        if f[0] in ("lib", "unit", "title", "url", "pin", "paths", "adapter") and len(f) == 2:
            if f[0] in v: die(f"{w}: {f[0]} twice")
            v[f[0]] = f[1]
        elif f[0] == "inc" and len(f) == 2: inc.append(f[1])
        elif f[0] == "src" and len(f) == 3: src.append((f[1], f[2]))
        elif f[0] == "config" and len(f) == 2 + len(columns): cfg.append(f[1:])
        elif f[0] == "crate" and len(f) == 3 and "crate" not in v: v["crate"], v["crateversion"] = f[1], f[2]
        else: die(f"{w}: not an input line for kind {kind} (config: the adapter and {' '.join(columns) or 'nothing'})")
    for k in ("lib", "title", "url", "pin", "paths", "adapter"):
        if k not in v: die(f"{inp}: no {k} line")
    v.setdefault("unit", v["lib"])
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", v["lib"]) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", v["unit"]):
        die(f"{inp}: lib and unit: lower-case letters, digits and '-'")
    if not re.fullmatch(r"[0-9a-f]{64}" if "crate" in v else r"[0-9a-f]{40}", v["pin"]):
        die(f"{inp}: pin: " + ("the .crate archive's sha256 (64 hex digits)" if "crate" in v else "a full commit (40 hex digits)"))
    form = "rust" if "crate" in v else FORMS.get(os.path.splitext(v["adapter"])[1])
    if form in refuse:
        die(f"the {form} form: {refuse[form]}")
    if form not in forms:
        die(f"{v['adapter']}: the form {form or '?'} is not one this kind's starter lays ({' '.join(forms)})")
    v["form"] = form
    if not cfg:
        die(f"{inp}: no config line")
    pat = (d.get("adapters") or [["^adapter"]])[0][0]
    for c in cfg:
        if not re.search(pat, c[0]): die(f"{inp}: config {c[0]}: not an adapter of kind {kind} ({pat})")
    if len({c[0] for c in cfg}) != len(cfg): die(f"{inp}: a configuration twice")
    for s, _ in src:
        if FORMS.get(os.path.splitext(s)[1]) not in ("c", "cpp"): die(f"{inp}: src {s}: a .c or .cpp file")
    v["ids"], v["idlist"] = ", ".join(c[0] for c in cfg), ";".join(c[0] for c in cfg)
    v["shorts"] = " ".join(re.sub(r"^adapter_", "", c[0]) for c in cfg)
    v["objs"] = " ".join(o for _, o in src)
    v["libid"] = v["lib"].replace("-", "_")
    v.setdefault("crate", ""); v.setdefault("crateversion", "")
    v["srcpaths"] = " ".join(f"{v['lib']}/{s}" for s, _ in src)
    v["incpaths"] = " ".join(v["lib"] if i == "." else f"{v['lib']}/{i}" for i in inc)
    lock = (d.get("lock") or [[None]])[0][0]
    unitdir = os.path.join(out, "libs", v["lib"], kind, v["unit"])
    if os.path.exists(os.path.join(out, "libs", v["lib"], kind)):
        die(f"{os.path.relpath(unitdir, out)}: the library has a unit of kind {kind} already")
    # the lines, by file: keyed frag lines and the unit's own files
    frag, own = {}, {}
    for w, path, anchor, scope, fm, text in lines:
        if path == "@lock":
            if not lock: die(f"{w}: @lock, but the descriptor names no lock")
            path = lock
        if scope == "lib": vs = [dict(v)]
        elif scope == "srcs": vs = [dict(v)] if src else []
        elif scope == "cfg": vs = [dict(v, id=c[0], short=re.sub(r"^adapter_", "", c[0]),
                                        **{k: ("" if x == "-" else x) for k, x in zip(columns, c[1:])}) for c in cfg]
        elif scope == "inc": vs = [dict(v, inc=i, incpath=v["lib"] if i == "." else f"{v['lib']}/{i}") for i in inc]
        elif scope == "src": vs = [dict(v, src=s, obj=o, form=FORMS[os.path.splitext(s)[1]]) for s, o in src]
        else: die(f"{w}: scope {scope!r} (lib, srcs, cfg, inc or src)")
        vs = [x for x in vs if fm == "*" or x["form"] == fm]
        if not vs: continue
        if anchor == "-":
            own.setdefault(path, []).extend(fill(text, x, w) for x in vs)
            continue
        k = anchor_key(tree, path, anchor)
        frag.setdefault(path, []).extend((k, fill(text, x, w)) for x in vs)
    slots = (d.get("slots") and (d.get("slot_table") or [["slots.txt"]])[0][0])
    if slots:
        p = f"kinds/{kind}/{slots}"
        frag.setdefault(p, []).insert(0, (anchor_key(tree, p, "END") + "-00", f"# {v['lib']}: its slot lines, written by "
                                          f"update.sh add (the kind's slot program, kinds.py slots)"))
    laid = []
    for path, kl in sorted(frag.items()):
        n, rows = {}, []
        for k, t in kl:
            if k.endswith("-00"):
                rows.append(f"{k[:6]}-{v['lib']}-00\t{t}")
                continue
            n[k] = n.get(k, 0) + 1
            rows.append(f"{k}-{v['lib']}-{n[k]:02d}\t{t}")
        p = os.path.join(unitdir, "frag", path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("".join(r + "\n" for r in rows))
        laid.append(os.path.relpath(p, out))
    for path, ls in own.items():
        p = os.path.join(unitdir, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("".join(x + "\n" for x in ls))
        laid.append(os.path.relpath(p, out))
    for w, path, fm, source in files:
        if fm != "*" and fm != form: continue
        p = os.path.join(unitdir, "files", fill(path, v, w))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(fill(open(os.path.join(tdir, source)).read(), v, f"{w} ({source})"))
        laid.append(os.path.relpath(p, out))
    for p in sorted(laid):
        print(f"laid: {p}")
    for fm, h in hand:
        if fm in ("*", form):
            print(f"by hand: {fill(h, v, 'hand')}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
