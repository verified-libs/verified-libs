#!/usr/bin/env python3
"""options-guard.py OPTIONS_JSON BOARD OUTDIR: method version 3 for the stress campaigns (the reviewer's ruling,
2026-12-09: a series starts only on a board whose option registers were read before it): OPTIONS_JSON must be a
reading of lab/tools/read-options.py (schema board-options/1) of BOARD (the firmware's board name, e.g. stm32h723),
every region read, taken before now and not more than MAX_AGE_H hours ago (default 6); it is copied to
OUTDIR/options.json, beside the campaign's runs. Exit 0, or 2 with the reason (the campaign then does not start)."""
import datetime, json, os, shutil, sys


def main(path, board, outdir):
    if not path or not os.path.isfile(path):
        sys.exit(f"options-guard: no options file ({path or 'OPTIONS not set'}): read the option registers before the "
                 f"series, lab/tools/read-options.py {board} FILE, and give it as OPTIONS=FILE (method version 3)")
    o = json.load(open(path))
    if o.get("schema") != "board-options/1" or o.get("board") != board:
        sys.exit(f"options-guard: {path}: not a reading of {board} (schema {o.get('schema')}, board {o.get('board')})")
    if not o.get("regions") or any("error" in r or "words" not in r for r in o["regions"]):
        sys.exit(f"options-guard: {path}: not every option register of {board} read")
    t = datetime.datetime.strptime(o["time"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    now = datetime.datetime.now(datetime.timezone.utc)
    age = (now - t).total_seconds() / 3600
    if age < 0 or age > float(os.environ.get("MAX_AGE_H", "6")):
        sys.exit(f"options-guard: {path}: read at {o['time']}, {age:.1f} h ago: not just before this series")
    os.makedirs(outdir, exist_ok=True)
    shutil.copyfile(path, os.path.join(outdir, "options.json"))
    print(f"options-guard: {board}'s option registers read at {o['time']} -> {outdir}/options.json")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
