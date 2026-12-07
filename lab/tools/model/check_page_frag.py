#!/usr/bin/env python3
"""The rules of a unit's page fragments (tools branch: each library's own check runs it on its units, and the site's
generators import it, so the rules exist once; the reviewer's ruling on the site layout D, 2026-12-07).

A wrong fragment is found in the library's own check, so one library cannot stop the release for the others.
Checked per unit directory (libs/<lib>/<kind>/<unit>), on its page/ fragments only:
  - every fragment is vl-page-frag/1 of a known file, with 6-digit positions and no key twice;
  - (a unit whose unit.tsv comparison is "-", held and in no release: the form above only)
  - a ring-buffer unit shown on the comparison (unit.json comparison "shown") has, for each of its configurations
    that has a libs-meta entry, a capabilities entry with the six readings, each value one of CAP_VALUES;
  - libs-meta two_cores.docs is stated | restricted | not stated, and a configuration that runs in two-core mode
    (firmware/nrf5340-rb-stress/decode.py MULTICORE_DOCUMENTED) has one;
  - the two_cores reading agrees with it (stated -> this configuration, restricted -> no; this configuration only if
    stated); a reading's "form" only on two_cores and equal to libs-meta two_cores_form speed_from;
  - no "timed" on overwrite, blocking or element_types; libs-meta mp and the "several" reading agree;
  - a reading's "row" (another configuration) names a configuration of the same unit or one with a libs-meta entry
    in the tree given by --tree (the joined file), else it is reported as a note, not an error.
Not checked here (needs other libraries' records; site/gen_libdata.py keeps it at the release): zero_copy "timed"
against the stress test's DMA mode.
Usage: check_page_frag.py UNIT_DIR ... [--tree ROOT]   exit 1 on an error
"""
import glob, json, os, re, sys

CAP_VALUES = ("this configuration", "another configuration", "with the application's lock", "no", "not stated", "not read")
READINGS = ("two_cores", "several", "overwrite", "blocking", "element_types", "zero_copy")
KNOWN = ("site/data/libs-meta.json", "site/data/capabilities.json", "site/data/contract-as.json",
         "site/data/kind-findings.json")


def multicore_documented(root):
    sys.path.insert(0, os.path.join(root, "firmware/nrf5340-rb-stress"))
    try:
        from decode import MULTICORE_DOCUMENTED
        return set(MULTICORE_DOCUMENTED)
    except ImportError:
        return set()


def check_unit(d, multicore=frozenset(), known_rows=frozenset()):
    errors, notes = [], []
    page = os.path.join(d, "page")
    frags = {}
    for p in sorted(glob.glob(os.path.join(page, "*.json"))):
        name = os.path.basename(p)
        try:
            fr = json.load(open(p, encoding="utf-8"))
        except ValueError as e:
            errors.append(f"{name}: not JSON ({e})")
            continue
        if name == "unit.json":
            frags[name] = fr
            continue
        if fr.get("schema") != "vl-page-frag/1" or fr.get("file") not in KNOWN:
            errors.append(f"{name}: not a page fragment of a known file")
            continue
        keys = [e[1] for e in fr["entries"]]
        if len(keys) != len(set(keys)):
            errors.append(f"{name}: a key twice")
        for e in fr["entries"]:
            if not (isinstance(e[0], str) and re.fullmatch(r"\d{6}", e[0])):
                errors.append(f"{name}: {e[1]!r}: position {e[0]!r} is not 6 digits")
        frags[name] = {e[1]: e[2] for e in fr["entries"]}
    unit = frags.get("unit.json") or {}
    ut = os.path.join(d, "unit.tsv")   # the split's unit facts, beside page/ (read first)
    if os.path.exists(ut):
        f = next(l.rstrip("\n").split("\t") for l in open(ut, encoding="utf-8") if l.strip() and not l.startswith("#"))
        unit = {"unit": f[0], "configurations": [c.strip() for c in f[3].split(";") if c.strip() and c.strip() != "-"],
                "comparison": {"off-comparison": "off", "-": "-"}.get(f[4], "shown")}
    meta, caps = frags.get("meta.json", {}), frags.get("capabilities.json", {})
    if unit.get("comparison") == "-":
        # a unit with no display fact (held: comparison "-" in its unit.tsv) is in no release; only the fragments' form
        # is checked here, the rules below when its unit.tsv says shown or off-comparison
        return errors, notes
    rows = set(unit.get("configurations", [])) | set(meta) | set(known_rows)
    # a mode of a row (meta mp speed_from, two_cores_form speed_from) is timed as the row's mode, not a row itself
    modes = {v for m in meta.values() if isinstance(m, dict) for v in
             list((m.get("mp") or {}).get("speed_from", {}).values()) + [(m.get("two_cores_form") or {}).get("speed_from")]}
    for n, m in meta.items():
        t = m.get("two_cores")
        if t and t.get("docs") not in ("stated", "restricted", "not stated"):
            errors.append(f"{n}: two_cores.docs must be stated, restricted or not stated")
        if n in multicore and not t:
            errors.append(f"{n}: runs in two-core mode but has no \"two_cores\" class (meta.json)")
        if unit.get("comparison", "shown") != "shown" or n in modes:
            continue
        c = caps.get(n)
        if c is None:
            errors.append(f"{n}: no capabilities entry (capabilities.json)")
            continue
        for k in READINGS:
            r = c.get(k)
            if r is None:
                errors.append(f"{n}: capabilities {k}: no reading")
                continue
            if r.get("value") not in CAP_VALUES:
                errors.append(f"{n}: capabilities {k}: value {r.get('value')!r}")
            if r.get("value") == "another configuration" and r.get("row") and r["row"] not in rows:
                notes.append(f"{n}: capabilities {k}: row {r['row']} is not of this unit (checked at the release)")
            if r.get("form") and (k != "two_cores" or r["form"] != (m.get("two_cores_form") or {}).get("speed_from")):
                errors.append(f"{n}: capabilities {k}: form {r['form']} is not meta's two_cores_form")
            if k in ("overwrite", "blocking", "element_types") and r.get("timed"):
                errors.append(f"{n}: capabilities {k}: marked timed, which no benchmark times")
        if any(k not in c for k in READINGS):
            continue
        want = {"stated": "this configuration", "restricted": "no"}.get((t or {}).get("docs"))
        if want and c["two_cores"]["value"] != want:
            errors.append(f"{n}: meta two_cores {t['docs']} but capabilities two_cores {c['two_cores']['value']}")
        if c["two_cores"]["value"] == "this configuration" and (t or {}).get("docs") != "stated":
            errors.append(f"{n}: capabilities two_cores 'this configuration' but meta does not say stated")
        if bool(m.get("mp")) != (c["several"]["value"] == "this configuration" or bool(c["several"].get("modes"))):
            errors.append(f"{n}: meta mp and capabilities several disagree")
    for n in caps:
        if n not in meta:
            errors.append(f"{n}: a capabilities entry without a meta entry")
    return errors, notes


def main():
    args = [a for a in sys.argv[1:]]
    root = None
    if "--tree" in args:
        i = args.index("--tree")
        root = args[i + 1]
        del args[i:i + 2]
    multicore, known = set(), set()
    if root:
        multicore = multicore_documented(root)
        p = os.path.join(root, "site/data/libs-meta.json")
        if os.path.exists(p):
            known = {k for k in json.load(open(p, encoding="utf-8")) if not k.startswith("_")}
    bad = 0
    for d in args:
        errors, notes = check_unit(d, multicore, known)
        for e in errors:
            print(f"FAIL {d}: {e}")
        for n in notes:
            print(f"note {d}: {n}")
        bad += bool(errors)
    print(f"{len(args)} units, {bad} with errors")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
