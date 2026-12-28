#!/usr/bin/env python3
"""take_written.py WT LIB TAKEN OUT...: update.sh's writers stage: LIB's files of each writer's output directory OUT into the
work tree WT: a result file WT does not have (an existing one is never rewritten: a record keeps its tools version), and a
use.json that is new or differs. Its directory is made when it is not there: a configuration that is named and not measured
has no other file (2026-12-27: the first four were lost, cp had no directory and nothing stopped). One line per file in
TAKEN; a copy that cannot be made ends it with exit 1."""
import filecmp, os, shutil, sys
if len(sys.argv) < 5:
    sys.exit(__doc__)
wt, lib, taken = sys.argv[1:4]
with open(taken, "w") as log:
    for out in sys.argv[4:]:
        for d, dirs, files in os.walk(os.path.join(out, "libs", lib)):
            dirs.sort()
            for n in sorted(files):
                src = os.path.join(d, n); rel = os.path.relpath(src, out); dst = os.path.join(wt, rel)
                if os.path.basename(d) == "results":
                    if os.path.lexists(dst):
                        continue
                    word = "new"
                elif n == "use.json":
                    if os.path.isfile(dst) and filecmp.cmp(src, dst, shallow=False):
                        continue
                    word = "changed" if os.path.lexists(dst) else "new"
                else:
                    continue
                try:
                    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
                except OSError as e:
                    sys.exit(f"take_written: {rel}: {e}")
                log.write(f"{word} {rel}\n")
