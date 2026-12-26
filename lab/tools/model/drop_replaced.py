"""drop_replaced.py WT LIB [--dry]: the results of a replaced record removed (RUNBOOK 4.1; the reviewer, 2026-12-20).

The timers, pools, CRC and protobuf kinds keep a record at one path (records/<kind>/<board>/<adapter>.json, a
configuration's undated copy such as records/timers-sizes/<board>.json): a new version's record replaces the old one in
place, and the old version's results would still name that path. In WT (a worktree of lib/LIB or its work ref), for
each configuration of those kinds: results of one test, board, mode and cores that name the same source paths are one
result written again; the newest (by its date, then its file name) stays and every older one is removed, its path
printed. Ring-buffer records sit in dated folders, so their results name different paths and stay as history; those
kinds are not read. From tools-v1.21.23 the four kinds' new records are dated too (configs/<id>/records/<series>-<date>/,
kinds.py place): a dated record's results name a path of their own, so they and the fixed records' older results
stay as history, and nothing of theirs is removed here; this step still removes what a record replaced in place. A second run removes nothing. --dry prints without removing. Exit 0; 2 on a result it cannot read.
Called at the end of update.sh's writers stage, and by hand after an update finished by hand."""
import glob
import json
import os
import sys

KINDS = ("timers", "pools", "crc", "protobuf")
args = [a for a in sys.argv[1:] if a != "--dry"]
dry = "--dry" in sys.argv[1:]
if len(args) != 2:
    sys.exit(__doc__)
wt, lib = args
n = 0
for k in KINDS:
    for rd in sorted(glob.glob(os.path.join(wt, "libs", lib, k, "*", "configs", "*", "results"))):
        groups = {}
        for f in sorted(glob.glob(os.path.join(rd, "*.json"))):
            try:
                d = json.load(open(f))
                key = (d["test"], d["board"], d.get("mode"), d.get("cores"), tuple(sorted(d["source"])))
                groups.setdefault(key, []).append((d["date"], os.path.basename(f), f))
            except (OSError, ValueError, KeyError, TypeError) as e:
                print(f"drop_replaced: {f}: {e!r}", file=sys.stderr)
                sys.exit(2)
        for key, rs in groups.items():
            for _, _, f in sorted(rs)[:-1]:
                print(os.path.relpath(f, wt))
                n += 1
                if not dry:
                    os.remove(f)
print(f"drop_replaced {lib}: {n} result(s) of a replaced record {'found' if dry else 'removed'}", file=sys.stderr)
