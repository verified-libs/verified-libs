#!/usr/bin/env python3
"""member_record.py TEST TREE ID CAMPAIGN_DIR OUT_DIR: one configuration's copy of a stress campaign (the reviewer's
ruling of 2026-12-14: a campaign's bundle may hold several libraries to save flash writes, but each configuration's
records stand on the tools and its own library alone).

TEST is isr (../nrf5340-rb-stress) or mp (../rb-mp-stress); ID the configuration (its use file in TREE, as
use_modes.py reads it); CAMPAIGN_DIR the campaign as it ran (OUTDIR: records, runs.tsv, options.json, libs.txt, ...).
OUT_DIR (new) gets, from the campaign and nothing else:
  - each record (*-stress-*.json) that holds a result of the configuration, filtered: the configuration's results and
    the control's (libs), its own image entries and the control's (images.libs, the bundles' libs), its own pins
    (libs_pinned, ../nrf5340-rb-stress/libpins.py) and the per-library lists cut to its own and the control's; every
    other field (the run's settings, the bundles' checksums, the run-level facts the validity rules read: the
    control's result, smp, mode, code location, time) as the campaign record has it; and "member_copy": the campaign
    record's file name and sha256, the image indices kept, this tool;
  - each coverage file (*.cov.json, the two-interrupt test) of such a record, cut to the configuration's and the
    control's entries (its "slot": the position in the mode's firmware table, use_modes.mp_tables);
  - runs.tsv with the record column as the file's name, without the runs whose record is not kept (another
    configuration's runs); options.json and tools.txt as they are; libs.txt as the configuration's own slots;
  - report.md made again from OUT_DIR by the test's own summarize.py, run as the campaign scripts run it (python3 in
    the test's directory); coverage.txt (mp) cut to the kept records' sections and
    the configuration's and the control's tables.
No other library's result, name, pin or image entry is in OUT_DIR. The same campaign and ID give the same OUT_DIR.
Exit 2 (nothing written) when the configuration is not in the campaign's records or a record does not hold the form."""
import glob, hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ISR_CONTROL_SLOT, MP_CONTROL_SLOT, MP_BASE = 35, 7, 64


def die(m):
    print(f"member_record: {m}", file=sys.stderr)
    sys.exit(2)


def tables(test, tree, cid):
    """(kept local slots, kept selection indices, name of the configuration's result per mode (None: any mode))"""
    sys.path.insert(0, HERE)
    import use_modes
    if test == "isr":
        out = use_modes.isr(tree, [cid])
        slots = {int(x) for x in out["LIBS"].split(",")}
        sys.path.insert(0, os.path.join(HERE, "..", "nrf5340-rb-stress"))
        import decode
        names = {None: {decode.LIBS[s] for s in slots}}
        return slots | {ISR_CONTROL_SLOT}, {s for s in slots} | {ISR_CONTROL_SLOT}, names
    out = use_modes.mp(tree, [cid])
    slots = {int(x) for x in out["LIBS"].split(",")}
    _, at = use_modes.mp_tables()
    names = {m: {at[(m, s)] for s in slots if (m, s) in at and s != MP_CONTROL_SLOT} for m in (1, 2, 3)}
    return slots, {MP_BASE + s for s in slots}, names


def positions(slots, m, pl):
    """the firmware-table positions (a coverage file's "slot") of slots in mode m, for a record built with pl's flags"""
    sys.path.insert(0, HERE)
    import use_modes
    _, _, where = use_modes.mp_tables(pos=True, own=bool(pl.get("own")), xlock=bool(pl.get("xlock")),
                                      embch=bool(pl.get("embch")))
    return {where[(m, s)] for s in slots if (m, s) in where}


def control(name):
    return name == "broken (negative control)" or name.startswith("control:")


def write(out, mode_of, pos_of, names, slots, test, src, dst):
    """OUT_DIR's files (main's description)"""
    for n, k in out.items():
        with open(os.path.join(dst, n), "w") as fh:
            json.dump(k, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        cov = os.path.join(src, n[:-5] + ".cov.json")
        if os.path.isfile(cov):
            # a coverage file's "slot" is the position in its mode's firmware table (use_modes.mp_tables): the entries
            # of the configuration's and the control's positions
            c = json.load(open(cov))
            kp = pos_of[n]
            c["libs"] = [x for x in c.get("libs") or [] if x.get("slot") in kp]
            with open(os.path.join(dst, n[:-5] + ".cov.json"), "w") as fh:
                json.dump(c, fh, indent=1, ensure_ascii=False)
                fh.write("\n")
    for f in ("options.json", "tools.txt"):
        if os.path.isfile(os.path.join(src, f)):
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
    # runs.tsv: the record column as the file's name (as place_records.sh always wrote it); a run whose record is not
    # kept (another configuration's run of the campaign) is left out, a run without a record ("-") stays
    rows = open(os.path.join(src, "runs.tsv")).read().split("\n")
    head = rows[0].split("\t")
    k_ = head.index("record") if "record" in head else None
    keep = [rows[0]]
    for row in rows[1:]:
        if not row:
            continue
        f = row.split("\t")
        if k_ is not None and k_ < len(f) and f[k_] != "-":
            f[k_] = os.path.basename(f[k_])
            if f[k_] not in out:
                continue
        keep.append("\t".join(f))
    with open(os.path.join(dst, "runs.tsv"), "w") as fh:
        fh.write("\n".join(keep) + "\n")
    if os.path.isfile(os.path.join(src, "libs.txt")):
        with open(os.path.join(dst, "libs.txt"), "w") as fh:
            fh.write(",".join(str(s) for s in sorted(slots - {ISR_CONTROL_SLOT if test == "isr" else MP_CONTROL_SLOT})) + "\n")
    fw = os.path.join(HERE, "..", "nrf5340-rb-stress" if test == "isr" else "rb-mp-stress")
    with open(os.path.join(dst, "report.md"), "w") as fh:
        subprocess.run(["python3", "summarize.py", os.path.abspath(dst)], cwd=fw, stdout=fh,
                       stderr=subprocess.STDOUT, check=True)
    if os.path.isfile(os.path.join(src, "coverage.txt")):
        # the two-interrupt test's coverage text, cut to the kept records' sections and in them to the configuration's
        # and the control's tables ("### <name>" or "### slot <position>"); it cannot be made again here (cov_report.py
        # needs the images, which are not placed)
        keep, rec_on, sub_on, m, kp = [], False, True, None, set()
        for ln in open(os.path.join(src, "coverage.txt")).read().splitlines(keepends=True):
            if ln.startswith("## "):
                rec_on, sub_on = ln[3:].strip() in out, True
                m, kp = mode_of.get(ln[3:].strip()), pos_of.get(ln[3:].strip(), set())
            elif ln.startswith("### ") and rec_on:
                h = ln[4:].strip()
                sub_on = h in names.get(m, set()) or (h.startswith("slot ") and h[5:].isdigit() and int(h[5:]) in kp)
            if rec_on and sub_on:
                keep.append(ln)
        with open(os.path.join(dst, "coverage.txt"), "w") as fh:
            fh.write("".join(keep))


def main(a):
    if len(a) != 6 or a[1] not in ("isr", "mp"):
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    test, tree, cid, src, dst = a[1], os.path.abspath(a[2]), a[3], a[4], a[5]
    if os.path.exists(dst):
        die(f"{dst} exists")
    slots, sel, names = tables(test, tree, cid)
    sys.path.insert(0, os.path.join(HERE, "..", "nrf5340-rb-stress"))
    import libpins
    recs = sorted(f for f in glob.glob(os.path.join(src, "*.json"))
                  if "-stress-" in os.path.basename(f) and not f.endswith(".cov.json"))
    out, mode_of, pos_of = {}, {}, {}
    for f in recs:
        raw = open(f, "rb").read()
        r = json.loads(raw)
        if (r.get("images") or {}).get("kind") != "per_library" and (r.get("per_lib") or {}).get("images") != "per_lib":
            die(f"{os.path.basename(f)}: not a record of one image per library")
        m = {"MPSC": 1, "SPMC": 2, "MPMC": 3}.get(r.get("mode", "").split(":")[0]) if test == "mp" else None
        mine = names[m] if test == "mp" else names[None]
        own = [l for l in r["libs"] if l["name"] in mine]
        if not own:
            continue   # a record of the campaign without this configuration's result (another one's run)
        if len(own) != len({l["name"] for l in own}):
            die(f"{os.path.basename(f)}: a result named twice")
        ctrl = [l for l in r["libs"] if control(l["name"])]
        if len(ctrl) != 1:
            die(f"{os.path.basename(f)}: {len(ctrl)} control results")
        k = dict(r)
        k["libs"] = [l for l in r["libs"] if l["name"] in mine or control(l["name"])]
        ims = dict(r["images"])
        ims["libs"] = {g: v for g, v in r["images"]["libs"].items() if int(g) in sel}
        if {int(g) for g in ims["libs"]} != sel:
            die(f"{os.path.basename(f)}: images {sorted(int(g) for g in r['images']['libs'])} do not hold {sorted(sel)}")
        ims["bundles"] = [dict(b, libs=[x for x in b["libs"] if x in sel]) for b in r["images"].get("bundles") or []]
        k["images"] = ims
        own_names = [l["name"] for l in own]
        k["libs_pinned"] = libpins.pins_for(own_names, r.get("libs_pinned") or [])
        pl = r.get("per_lib")
        if isinstance(pl, dict):
            pl = dict(pl)
            for key in ("bundle_libs", "libs_run", "not_run"):
                if isinstance(pl.get(key), list):
                    pl[key] = [x for x in pl[key] if x in slots]
            if isinstance(pl.get("unfinished"), list):
                pl["unfinished"] = [x for x in pl["unfinished"] if not isinstance(x, str) or x in own_names]
            k["per_lib"] = pl
        for key in ("did_not_finish", "not_run"):
            if isinstance(r.get(key), list):
                k[key] = [x for x in r[key] if not isinstance(x, str) or x in own_names or control(x)]
        if isinstance(r.get("starved"), list):
            k["starved"] = [x for x in r["starved"] if any(x == n or x.startswith(n + " / ") for n in own_names)]
        k["member_copy"] = {"of": os.path.basename(f), "of_sha256": hashlib.sha256(raw).hexdigest(),
                            "kept": sorted(sel), "made_by": "firmware/common/member_record.py"}
        out[os.path.basename(f)] = k
        mode_of[os.path.basename(f)] = m
        if test == "mp":
            pos_of[os.path.basename(f)] = positions(slots, m, r.get("per_lib") or {})
    if not out:
        die(f"{cid}: no record of {src} holds its result")
    # written under a new directory beside dst, with dst's own name (report.md's title is the directory's name), and
    # moved to dst when complete: a failure leaves nothing at dst
    fin = os.path.abspath(dst)
    part = os.path.join(os.path.dirname(fin), ".member_record." + os.path.basename(fin))
    if os.path.exists(part):
        die(f"{part} exists")
    dst = os.path.join(part, os.path.basename(fin))
    os.makedirs(dst)
    try:
        write(out, mode_of, pos_of, names, slots, test, src, dst)
    except BaseException:
        shutil.rmtree(part, ignore_errors=True)
        raise
    os.rename(dst, fin)
    os.rmdir(part)
    print(f"member_record: {cid}: {len(out)} of {len(recs)} records of {os.path.basename(os.path.normpath(src))} -> {fin}")


if __name__ == "__main__":
    main(sys.argv)
