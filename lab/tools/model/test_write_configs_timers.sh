#!/bin/bash
# test_write_configs_timers.sh TREE TIMERS_JSON [HELD_TREE]: write_configs.py --kind timers on a release tree with the
# timers units' use-read.tsv: (1) twice the same bytes; (2) the written use and result files are the tree's, byte for
# byte (same_as_tree.py; TIMERS_JSON is no longer read, kept for the callers); (3) that check is not blind: a changed
# number, a missing and an extra result file are each reported; (4) a
# concurrency record whose scenario class and the use file's disagree stops the run; (5) with HELD_TREE (TREE with a
# held unit's branch joined): the shown configurations' output is byte for byte the same, the held unit's configurations
# are written there only, and every one of its results comes from a held/ path; (4b) a scenario within its
# documentation with no quote of the library's words stops the run.
# Usage from a tools checkout; exit 0: as expected.
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); [ $# -ge 2 ] && [ $# -le 3 ] || { sed -n '2,9p' "$0" >&2; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-configs-timers.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
tree=$1; tj=$2; held=${3:-}; fails=0
python3 -I "$H/write_configs.py" "$tree" "$T/a" --kind timers > "$T/a.txt" || { echo "FAIL first run"; exit 1; }
python3 -I "$H/write_configs.py" "$tree" "$T/b" --kind timers > "$T/b.txt" || { echo "FAIL second run"; exit 1; }
if diff -r "$T/a" "$T/b" > /dev/null && cmp -s "$T/a.txt" "$T/b.txt"; then
    echo "ok   the same bytes twice: $(cat "$T/a.txt")"
else
    echo "FAIL two runs differ"; fails=$((fails + 1))
fi
# (2) the writer's files are the tree's, byte for byte (same_as_tree.py; until 2026-12-14 a compare with the published
# page data through the pages' own code, which stopped running when that code changed)
if python3 -I "$H/same_as_tree.py" "$T/a" "$tree" timers > "$T/c.txt"; then
    echo "ok   $(tail -1 "$T/c.txt")"
else
    echo "FAIL the writer's files are not the tree's: $(tail -1 "$T/c.txt")"; head -n 5 "$T/c.txt" | sed 's/^/     /'; fails=$((fails + 1))
fi
cp -r "$T/a" "$T/n"
python3 -I - "$T/n" <<'EOF'
import glob, json, os, sys
L = sys.argv[1] + "/libs/*/timers/*/configs/*/results/"
f = sorted(glob.glob(L + "cycles-*.json"))[0]; d = json.load(open(f))
op = sorted(d["values"])[0]; d["values"][op]["on"]["1"] = [-1, -1]; json.dump(d, open(f, "w"))
f = sorted(glob.glob(L + "isr-*.json"))[0]; d = json.load(open(f)); d["values"]["trials"] += 1; json.dump(d, open(f, "w"))
fs = sorted(glob.glob(L + "size-*.json")); os.remove(fs[0])
d = dict(json.load(open(fs[1])), test="speed"); json.dump(d, open(os.path.join(os.path.dirname(fs[1]), "speed-extra.json"), "w"))
EOF
# (3) the check is not blind: the planted faults against the writer's own files (a changed number, a missing and an
# extra result file)
python3 -I "$H/same_as_tree.py" "$T/n" "$T/a" timers > "$T/n.txt"; rc=$?
d=$(grep -c '^DIFFERS' "$T/n.txt"); m=$(grep -c '^GONE' "$T/n.txt"); u=$(grep -c '^NEW' "$T/n.txt")
if [ $rc = 1 ] && [ "$d" -ge 2 ] && [ "$m" -ge 1 ] && [ "$u" = 1 ]; then
    echo "ok   planted faults reported: $d differ, $m gone, $u new"
else
    echo "FAIL planted faults not all reported (exit $rc; $d differ, $m gone, $u new)"; fails=$((fails + 1))
fi
m=$T/m; mkdir -p "$m/libs/z/timers/z" "$m/kinds/timers" "$m/records/timers-isr/400/nrf5340"
printf '# unit\tkind\trepository\tconfigurations\tcomparison\ntimers/z\ttimers\t-\tadapter_z\tshown\n' > "$m/libs/z/timers/z/unit.tsv"
printf 'adapter_z c Z timers (C)\n' > "$m/kinds/timers/configs.txt"
printf 'adapter_z\tscenario-S1\tnothing\tz.h:1\nadapter_z\tscenario-S1-class\toutside its documentation\t-\n' > "$m/libs/z/timers/z/use-read.tsv"
printf '{"schema": "timers-isr/1", "adapter": "adapter_z", "class": {"S1": "within", "S2": "na"}, "verdict": {}, "time": "2099-12-31T00:00:00Z", "n_max": 1, "bundle": 1, "mode": "series", "result": {"r": []}}\n' \
    > "$m/records/timers-isr/400/nrf5340/adapter_z.json"
if ! python3 -I "$H/write_configs.py" "$m" "$T/mo" --kind timers > "$T/m.txt" 2>&1 && grep -q 'S1 class within' "$T/m.txt"; then
    echo "ok   a scenario class that disagrees with the use file stops the run"
else
    echo "FAIL the scenario class and the use file disagree, and the run went on ($(tail -1 "$T/m.txt"))"; fails=$((fails + 1))
fi
# (4b) the quote rule: a scenario within its documentation with only our note, no words of the library's, stops the run
printf 'adapter_z\tscenario-S1-note\tours\tz.h:1\nadapter_z\tscenario-S1-class\twithin its documentation\t-\n' > "$m/libs/z/timers/z/use-read.tsv"
if ! python3 -I "$H/write_configs.py" "$m" "$T/mo2" --kind timers > "$T/m2.txt" 2>&1 && grep -q "needs the library's words" "$T/m2.txt"; then
    echo "ok   a scenario within its documentation with no quote of the library's words stops the run"
else
    echo "FAIL a scenario within its documentation without a quote went on ($(tail -1 "$T/m2.txt"))"; fails=$((fails + 1))
fi
if [ -n "$held" ]; then
    python3 -I "$H/write_configs.py" "$held" "$T/h" --kind timers > /dev/null || { echo "FAIL the held tree"; exit 1; }
    extra=$(cd "$T/h" && find libs kinds -type f | sort | comm -13 <(cd "$T/a" && find libs kinds -type f | sort) - | cut -d/ -f2-4 | sort -u)
    same=$(diff -r -x not-migrated-timers.tsv -x "$(echo "$extra" | head -1 | cut -d/ -f1)" "$T/a" "$T/h" > /dev/null && echo yes)
    notheld=$(cd "$T/h" && for f in $(find libs -path "*/$(echo "$extra" | head -1)/*/results/*.json"); do
        python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); print("" if d["test"] == "size" or all("/held/" in s for s in d["source"]) else sys.argv[1])' "$f"; done | grep -c .)
    if [ "$(echo "$extra" | grep -c .)" = 1 ] && [ "$same" = yes ] && [ "$notheld" = 0 ]; then
        echo "ok   the held unit ($extra) written only from the tree that joins it; the shown output unchanged; its results from held/ paths (sizes: the shared file)"
    else
        echo "FAIL the held unit's path (extra: $extra; shown the same: ${same:-no}; results not from held/: $notheld)"; fails=$((fails + 1))
    fi
fi
echo "test_write_configs_timers: $fails cases not as expected"; [ $fails = 0 ]
