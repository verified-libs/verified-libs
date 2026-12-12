#!/bin/bash
# test_write_configs_crc.sh TREE CRC_JSON: write_configs.py --kind crc on a release tree with the CRC units' use-read.tsv
# and the sizes records (records/crc/sizes/, crc-sizes/1): (1) twice the same bytes; (2) compare_crc.py finds every value
# of CRC_JSON (the published site/data/crc.json of the same release) in the output, no result file unused; (3) the
# compare is not blind: a changed cycle range, a changed size, a missing and an extra result file are each reported;
# (4) a result on a board the use file says the configuration cannot run on stops the run (a board's CRC unit).
# Usage from a tools checkout; exit 0: as expected.
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); [ $# -eq 2 ] || { sed -n '2,6p' "$0" >&2; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-configs-crc.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
tree=$1; cj=$2; fails=0
python3 -I "$H/write_configs.py" "$tree" "$T/a" --kind crc > "$T/a.txt" || { echo "FAIL first run"; exit 1; }
python3 -I "$H/write_configs.py" "$tree" "$T/b" --kind crc > "$T/b.txt" || { echo "FAIL second run"; exit 1; }
if diff -r "$T/a" "$T/b" > /dev/null && cmp -s "$T/a.txt" "$T/b.txt"; then
    echo "ok   the same bytes twice: $(cat "$T/a.txt")"
else
    echo "FAIL two runs differ"; fails=$((fails + 1))
fi
if python3 -I "$H/compare_crc.py" "$tree" "$T/a" "$cj" > "$T/c.txt"; then
    echo "ok   $(tail -1 "$T/c.txt")"
else
    echo "FAIL the compare: $(tail -1 "$T/c.txt")"; fails=$((fails + 1))
fi
cp -r "$T/a" "$T/n"
python3 -I - "$T/n" <<'EOF'
import glob, json, os, sys
L = sys.argv[1] + "/libs/*/crc/*/configs/*/results/"
f = sorted(glob.glob(L + "cycles-*.json"))[0]; d = json.load(open(f)); d["values"]["cycles"]["on"]["0"]["16"] = [-1, -1]; json.dump(d, open(f, "w"))
f = sorted(glob.glob(L + "size-*.json"))[0]; d = json.load(open(f)); d["values"]["flash_bytes"] += 1; json.dump(d, open(f, "w"))
fs = sorted(glob.glob(L + "size-*.json")); os.remove(fs[1])
d = dict(json.load(open(fs[2])), test="speed"); json.dump(d, open(os.path.join(os.path.dirname(fs[2]), "speed-extra.json"), "w"))
EOF
python3 -I "$H/compare_crc.py" "$tree" "$T/n" "$cj" > "$T/n.txt"; rc=$?
d=$(grep -c '^DIFFERS' "$T/n.txt"); m=$(grep -c '^MISSING' "$T/n.txt"); u=$(grep -c '^UNUSED' "$T/n.txt")
if [ $rc = 1 ] && [ "$d" -ge 2 ] && [ "$m" -ge 1 ] && [ "$u" = 1 ]; then
    echo "ok   planted faults reported: $d differ, $m missing, $u unused"
else
    echo "FAIL planted faults not all reported (exit $rc; $d differ, $m missing, $u unused)"; fails=$((fails + 1))
fi
m=$T/m; mkdir -p "$m/kinds/crc/ours" "$m/records/crc/nrf5340"
printf 'adapter_hw_z c the board'"'"'s CRC unit (our code)\n' > "$m/kinds/crc/configs.txt"
printf '# unit\tkind\trepository\tconfigurations\tcomparison\ncrc/ours\tcrc\t-\tadapter_hw_z\tours, not a library\n' > "$m/kinds/crc/ours/unit.tsv"
printf 'adapter_hw_z\trole\trow\t-\nadapter_hw_z\tboards\tpico2\tno unit\n' > "$m/kinds/crc/ours/use-read.tsv"
printf '{"schema": "crc-bench/2", "adapter": "adapter_hw_z", "board": "nRF5340 DK", "board_decoded": "x", "core": "application (Cortex-M33)", "clock_hz": 1, "bench_commit": "x", "images": [{"place": 0, "runs": [{"pass": 1, "time": "2099-12-31T00:00:00Z", "results": {}, "baseline": {}}]}]}\n' \
    > "$m/records/crc/nrf5340/adapter_hw_z.json"
if ! python3 -I "$H/write_configs.py" "$m" "$T/mo" --kind crc > "$T/m.txt" 2>&1 && grep -q 'says it cannot run' "$T/m.txt"; then
    echo "ok   a result on a board its use file excludes stops the run"
else
    echo "FAIL a result on an excluded board went on ($(tail -1 "$T/m.txt"))"; fails=$((fails + 1))
fi
echo "test_write_configs_crc: $fails cases not as expected"; [ $fails = 0 ]
