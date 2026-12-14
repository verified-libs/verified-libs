#!/usr/bin/env python3
"""ledger.py WT RESULTS COMMIT TAG WALL: append the ledger lines of a passed check (check-lib.sh's results.tsv) to the
units' ledger.tsv files in WT (a worktree of the library branch): one line per record that is MATCH (LAYOUT.md); a
record that stays at its earlier tag (check-lib.sh "stays") gets none:
record, image checksum (a configuration's copy of a campaign record: its own images' and the control's flash bytes),
measured with (the record's own commit), rebuilds identical at COMMIT, TAG, MATCH, ELF
same|differs, WALL (the check's seconds), date. A record is the unit's whose libs/<lib>/<kind>/<unit>/files/ (or
common/files/) holds it, or (tools-v1.17) a campaign's record under a configuration of the unit, named by its path
libs/<lib>/<kind>/<unit>/configs/<id>/records/<campaign>/<file>.json. Refuses when any record of RESULTS is not MATCH, "stays" or "not checked: no image checksum"."""
import datetime, glob, json, os, re, sys

HEAD = "# record\timage checksum\tmeasured with\trebuilds identical at\ttools\tflash bytes\tELF file\twall s\tdate\n"


def checksum(rec):
    for k in ("image_sha256", "images_sha256"):
        if k in rec:
            return rec[k]
    # a configuration's copy of a campaign record (firmware/common/member_record.py, the reviewer's ruling of
    # 2026-12-14): what its check compares, its own images' flash bytes (image_sha256, by image index), joined by commas
    if isinstance(rec.get("member_copy"), dict) and isinstance(rec.get("images"), dict):
        ims = rec["images"].get("libs") or {}
        return ",".join(ims[g]["image_sha256"] for g in sorted(ims, key=int) if "image_sha256" in ims[g]) or "-"
    # a stress record: its bundles' checksums (each bundle's ELF is one loadable segment, the boot stub and every
    # image at its address: the flashed bytes and addresses), joined by commas
    b = (rec.get("images") or {}).get("bundles") if isinstance(rec.get("images"), dict) else None
    if b:
        return ",".join(x["sha256"] for x in b)
    return "-"


def measured(rec):
    for k in ("bench_commit", "source_commit", "commit"):
        if k in rec:
            return rec[k]
    return rec.get("build", {}).get("bench_commit", "-")


def main(wt, results, commit, tag, wall):
    rows = [l.rstrip("\n").split("\t", 2) for l in open(results) if l.strip()]
    # "stays": a record that keeps the tag of its earlier MATCH line (check-lib.sh, stays.py; the owner's rule of
    # 2026-12-12): no new line, its old one stands
    bad = [r for r in rows if r[1] not in ("MATCH", "stays") and not (r[1] == "not checked" and r[2] == "no image checksum")]
    if bad:
        sys.exit(f"not a passed check: {bad[0][0]} {bad[0][1]}")
    where = {}
    for f in glob.glob(os.path.join(wt, "libs", "*", "**", "files", "records", "**", "*.json"), recursive=True):
        rel = os.path.relpath(f, wt).split("/files/", 1)
        where[rel[1]] = os.path.join(wt, rel[0])
    today = datetime.date.today().isoformat()
    n = 0
    for rec_path, result, line in rows:
        if result != "MATCH":
            continue
        unit = where.get(rec_path)
        recfile = os.path.join(wt, unit, "files", rec_path) if unit else None
        # tools-v1.17: a campaign's record placed under a configuration (libs/<lib>/<kind>/<unit>/configs/<id>/
        # records/<campaign>/<file>.json, place_records.sh), named by that path from the tree's root
        m = re.match(r"^(libs/[^/]+/[^/]+/[^/]+)/configs/[^/]+/records/[^/]+/[^/]+\.json$", rec_path)
        if unit is None and m and os.path.isfile(os.path.join(wt, rec_path)):
            unit, recfile = os.path.join(wt, m.group(1)), os.path.join(wt, rec_path)
        if unit is None:
            sys.exit(f"{rec_path}: not a record of this branch")
        rec = json.load(open(recfile))
        elf = "differs" if "ELF file" in line and "differ" in line else "same"
        led = os.path.join(unit, "ledger.tsv")
        new = not os.path.exists(led)
        with open(led, "a") as f:
            if new:
                f.write(HEAD)
            f.write("\t".join([rec_path, checksum(rec), str(measured(rec))[:12], commit[:12], tag, "MATCH", elf, str(wall), today]) + "\n")
        n += 1
    print(f"ledger: {n} lines")


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(*sys.argv[1:])
