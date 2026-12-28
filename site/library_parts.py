"""What the kinds' parts of the library pages share (site/library_pages.py): a kind's own part is library_part() in the
module its entry in site/kinds.json names ("library_page"), and it writes its sentences and cells with these."""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kindgen   # noqa: E402

DASH = "–"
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


def short(name, lib):
    """a configuration's name on its library's own page: without the library's at the front, where that leaves a name"""
    if name.casefold().startswith(lib.casefold()):
        rest = name[len(lib):].lstrip(" ,")
        if rest and rest[0].isalpha() and not name[len(lib)].isalnum():   # a version or a language alone is no name
            return rest
    return name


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
    if lo[0] == hi[0]:   # one board has both ends: no board is named for a difference that is not there
        return f"{a} to {z} {unit}"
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
