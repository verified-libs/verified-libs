#!/bin/bash
# test_write_configs_pools.sh TREE POOLS_JSON: write_configs.py --kind pools (tools-v1.11) on a release tree with the
# pools units' use-read.tsv: (1) twice the same bytes; (2) compare_pools.py finds every value of POOLS_JSON (the
# published site/data/pools.json of the same release) in the output, and no result file unused; (3) the compare is not
# blind: a changed number, a changed source, a missing and an extra result file are each reported; (4) a concurrency
# record whose class says "within its documentation" for a configuration whose use file declares no use from
# interrupts stops the run; (5) the ring buffers' output is the same with and without --kind rb.
# Usage from a tools checkout; exit 0: as expected.
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); [ $# -eq 2 ] || { sed -n '2,7p' "$0" >&2; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-configs-pools.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
tree=$1; pj=$2; fails=0
python3 -I "$H/write_configs.py" "$tree" "$T/a" --kind pools > "$T/a.txt" || { echo "FAIL first run"; exit 1; }
python3 -I "$H/write_configs.py" "$tree" "$T/b" --kind pools > "$T/b.txt" || { echo "FAIL second run"; exit 1; }
if diff -r "$T/a" "$T/b" > /dev/null && cmp -s "$T/a.txt" "$T/b.txt"; then
    echo "ok   the same bytes twice: $(cat "$T/a.txt")"
else
    echo "FAIL two runs differ"; fails=$((fails + 1))
fi
if python3 -I "$H/compare_pools.py" "$tree" "$T/a" "$pj" > "$T/c.txt"; then
    echo "ok   $(tail -1 "$T/c.txt")"
else
    echo "FAIL the compare: $(tail -1 "$T/c.txt")"; fails=$((fails + 1))
fi
# (2b) tools-v1.18: a newer run placed under its configuration (configs/<id>/records/pools-<date>/<board>.json with its
# tree's tools.txt) gives cycles of its own date and tools, and the baseline row takes it in place of the older record
tp=$T/tp; mkdir -p "$tp"; for e in "$tree"/*; do [ "$(basename "$e")" = libs ] || ln -s "$e" "$tp/"; done; cp -a "$tree/libs" "$tp/"
pd="$tp/libs/heapless/pools/heapless-pool/configs/heapless/records/pools-2099-01-02"; mkdir -p "$pd"
python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1]))
for im in d["images"]:
    for r in im["runs"]: r["time"] = "2099-01-02" + r["time"][10:]
open(sys.argv[2], "w").write(json.dumps(d))' "$tree/records/pools/nrf5340/adapter_heapless.json" "$pd/nrf5340.json"
echo tools-v9.12 > "$pd/tools.txt"
python3 -I "$H/write_configs.py" "$tp" "$T/p" --kind pools > /dev/null || { echo "FAIL write_configs with a placed pools record"; exit 1; }
f=$(find "$T/p" -path '*/configs/heapless/results/cycles-nrf5340dk-none-1c-2099-01-02.json')
g=$(find "$T/p" -path '*/results/cycles-nrf5340dk-*' -path '*ref*' | head -1)
if [ -n "$f" ] && [ -n "$g" ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); r=json.load(open(sys.argv[2]))
p="libs/heapless/pools/heapless-pool/configs/heapless/records/pools-2099-01-02/nrf5340.json"
sys.exit(0 if d["tools"] == "tools-v9.12" and not {"values", "source", "date", "baseline"} & set(r) else 1)' "$f" "$g"; then
    echo "ok   a newer pools run placed under its configuration: its own dated cycles and tools; the baseline's stored result holds no values, source or date (the page makes its range from the records)"
else
    echo "FAIL the placed pools run ($f; $g)"; fails=$((fails + 1))
fi
# (3) four planted faults, each must be reported
cp -r "$T/a" "$T/n"
python3 -I - "$T/n" <<'EOF'
import glob, json, os, re, sys
def keys(test):
    """the result files of each key (configuration, test, board), oldest first: a key with a newer dated record (option
    B's riders) has several, and the compare reads the newest (as the page shows it)"""
    k = {}
    for f in sorted(glob.glob(sys.argv[1] + f"/libs/*/pools/*/configs/*/results/{test}-*.json")):
        k.setdefault(re.sub(r"-[0-9]{4}-[0-9]{2}-[0-9]{2}(-[^/]*)?[.]json$", "", f), []).append(f)
    return [v for _, v in sorted(k.items())]
f = keys("cycles")[0][-1]
d = json.load(open(f)); d["values"]["on"]["init"] = [-1, -1]; json.dump(d, open(f, "w"))
f = keys("size")[0][-1]
d = json.load(open(f)); d["source"] = ["records/pools/x.json"]; d["values"]["flash_bytes"] = -1; json.dump(d, open(f, "w"))
ks = keys("isr")
for f in ks[0]:
    os.remove(f)   # every dated file of the key: the key is missing
f = ks[1][-1]
d = dict(json.load(open(f)), test="speed"); json.dump(d, open(os.path.join(os.path.dirname(f), "speed-extra.json"), "w"))
EOF
python3 -I "$H/compare_pools.py" "$tree" "$T/n" "$pj" > "$T/n.txt"; rc=$?
d=$(grep -c '^DIFFERS' "$T/n.txt"); m=$(grep -c '^MISSING' "$T/n.txt"); u=$(grep -c '^UNUSED' "$T/n.txt")
if [ $rc = 1 ] && [ "$d" -ge 2 ] && [ "$m" -ge 1 ] && [ "$u" = 1 ]; then
    echo "ok   planted faults reported: $d differ, $m missing, $u unused"
else
    echo "FAIL planted faults not all reported (exit $rc; $d differ, $m missing, $u unused)"; fails=$((fails + 1))
fi
# (4) a made-up tree: one library configuration with no "interrupts" row, its concurrency record of class within
m=$T/m; mkdir -p "$m/libs/z/pools/z" "$m/kinds/pools" "$m/records/pools-isr/nrf5340"
printf '# unit\tkind\trepository\tconfigurations\tcomparison\npools/z\tpools\t-\tadapter_z\tshown\n' > "$m/libs/z/pools/z/unit.tsv"
printf 'adapter_z c Z pool (C)\n' > "$m/kinds/pools/configs.txt"
printf 'adapter_z\tdocumented\tnothing\tz.h:1\n' > "$m/libs/z/pools/z/use-read.tsv"
printf '{"schema": "pools-isr/1", "adapter": "adapter_z", "class": "within", "time": "2099-12-31T00:00:00Z", "result": {"c": [{"trials": 1, "inside": 1, "faults": {}}, {"trials": 1, "inside": 1, "faults": {}}]}}\n' \
    > "$m/records/pools-isr/nrf5340/adapter_z.json"
if ! python3 -I "$H/write_configs.py" "$m" "$T/mo" --kind pools > "$T/m.txt" 2>&1 && grep -q 'class within' "$T/m.txt"; then
    echo "ok   a record within its documentation for a use file that declares no use from interrupts stops the run"
else
    echo "FAIL the class and the use file disagree, and the run went on ($(tail -1 "$T/m.txt"))"; fails=$((fails + 1))
fi
# (5) the ring buffers: --kind rb is the default
python3 -I "$H/write_configs.py" "$tree" "$T/r1" > "$T/r1.txt" && python3 -I "$H/write_configs.py" "$tree" "$T/r2" --kind rb > "$T/r2.txt"
if diff -r "$T/r1" "$T/r2" > /dev/null && cmp -s "$T/r1.txt" "$T/r2.txt"; then
    echo "ok   the ring buffers' output the same with and without --kind rb"
else
    echo "FAIL --kind rb changes the ring buffers' output"; fails=$((fails + 1))
fi
echo "test_write_configs_pools: $fails cases not as expected"; [ $fails = 0 ]
