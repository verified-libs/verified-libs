#!/usr/bin/env python3
"""Cases of check_page_frag.py on a copy of one released unit (lwrb): the unit as it is passes; each broken copy
fails for its reason. Usage: test_check_page_frag.py (from the repository root); exit 1 if a case is not as expected."""
import glob, json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_page_frag import check_unit   # noqa: E402

SRC = glob.glob("libs/*/rb/lwrb")[0]
NAME = "lwrb (C)"


def case(label, change, want, multicore=frozenset(), comparison=None):
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, "u")
        shutil.copytree(SRC, d)
        if change:
            change(os.path.join(d, "page"))
        if comparison:   # the split's unit.tsv beside page/, with this display fact
            open(os.path.join(d, "unit.tsv"), "w", encoding="utf-8").write(
                f"rb/lwrb\trb\thttps://github.com/MaJerle/lwrb\t{NAME}\t{comparison}\n")
        errors, _ = check_unit(d, multicore)
        ok = (not errors) if want is None else any(want in e for e in errors)
        print(("ok  " if ok else "FAIL") + f" {label}: {errors[:2] if errors else 'no error'}")
        return ok


def edit(fname, fn):
    def go(page):
        p = os.path.join(page, fname)
        fr = json.load(open(p, encoding="utf-8"))
        fn(fr)
        open(p, "w", encoding="utf-8").write(json.dumps(fr))
    return go


def cap(fr):
    return next(e for e in fr["entries"] if e[1] == NAME)[2]


def meta(fr):
    return next(e for e in fr["entries"] if e[1] == NAME)[2]


results = [
    case("the unit as it is", None, None),
    case("the unit as it is, its configuration two-core", None, None, multicore={NAME}),
    case("a reading missing", edit("capabilities.json", lambda f: cap(f).pop("overwrite")), "no reading"),
    case("a value not of the list", edit("capabilities.json", lambda f: cap(f)["blocking"].update(value="yes")),
         "value 'yes'"),
    case("a form on a reading other than two_cores", edit("capabilities.json",
         lambda f: cap(f)["several"].update(form="x")), "is not meta's two_cores_form"),
    case("timed on overwrite", edit("capabilities.json", lambda f: cap(f)["overwrite"].update(timed=True)),
         "marked timed"),
    case("two_cores docs not of the list", edit("meta.json", lambda f: meta(f)["two_cores"].update(docs="maybe")),
         "two_cores.docs must be"),
    case("two-core configuration without a class", edit("meta.json", lambda f: meta(f).pop("two_cores")),
         "has no \"two_cores\" class", multicore={NAME}),
    case("meta mp and several disagree", edit("meta.json", lambda f: meta(f).update(mp={"modes": ["MPSC"]})),
         "mp and capabilities several disagree"),
    case("a key twice", edit("meta.json", lambda f: f["entries"].append(list(f["entries"][0]))), "a key twice"),
    case("a position not of 6 digits", edit("meta.json", lambda f: f["entries"][0].__setitem__(0, "12")),
         "is not 6 digits"),
    case("capabilities without meta", edit("meta.json", lambda f: f.update(entries=[])),
         "a capabilities entry without a meta entry"),
    case("no capabilities entry", edit("capabilities.json", lambda f: f.update(entries=[])),
         "no capabilities entry"),
    case("not a page fragment", edit("meta.json", lambda f: f.update(schema="x")), "not a page fragment"),
    case("unit.tsv shown, no capabilities entry", edit("capabilities.json", lambda f: f.update(entries=[])),
         "no capabilities entry", comparison="shown"),
    case("unit.tsv held (\"-\"), no capabilities entry, two-core without a class",
         lambda pg: (edit("capabilities.json", lambda f: f.update(entries=[]))(pg),
                     edit("meta.json", lambda f: meta(f).pop("two_cores"))(pg)), None, multicore={NAME}, comparison="-"),
    case("unit.tsv held (\"-\"), a key twice", edit("meta.json", lambda f: f["entries"].append(list(f["entries"][0]))),
         "a key twice", comparison="-"),
]
print(f"{sum(results)} of {len(results)} cases as expected")
sys.exit(0 if all(results) else 1)
