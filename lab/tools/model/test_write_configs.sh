#!/bin/bash
# test_write_configs.sh TREE [ARG...]: write_configs.py (1) run twice on a release tree (ARG: its --contract/--genmc
# inputs) gives the same bytes and writes at least one configuration; (2) a campaign's records placed under a
# configuration (configs/<id>/records/<campaign>/, as place_records.sh puts them) become its result file with no other
# step: a made-up tree of one configuration and two made-up ISR records (one run caught by the control, one not).
# Usage from a tools checkout; exit 0: as expected.
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); R=$(cd "$H/../../.." && pwd); [ $# -ge 1 ] || { sed -n '2,6p' "$0" >&2; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-configs.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
tree=$1; shift; fails=0
python3 -I "$H/write_configs.py" "$tree" "$T/a" "$@" > "$T/a.txt" || { echo "FAIL first run"; exit 1; }
python3 -I "$H/write_configs.py" "$tree" "$T/b" "$@" > "$T/b.txt" || { echo "FAIL second run"; exit 1; }
n=$(find "$T/a" -name use.json -path '*/configs/*' | wc -l)
if diff -r "$T/a" "$T/b" > /dev/null && cmp -s "$T/a.txt" "$T/b.txt" && [ "$n" -gt 0 ]; then
    echo "ok   the same bytes twice, $n use files, $(find "$T/a" -path '*/results/*' | wc -l) results"
else
    echo "FAIL two runs differ, or no configuration written ($n)"; fails=$((fails + 1))
fi
# (2) a made-up tree: one configuration (its use declares interrupts), a campaign of two runs under it
m=$T/m; u=$m/libs/x/rb/x; c=$u/configs/lwrb/records/overnight-20991231T000000Z-nucleo-g474re
mkdir -p "$c" "$m/firmware" && ln -s "$R/firmware/nrf5340-rb-stress" "$m/firmware/nrf5340-rb-stress"
printf '# unit\tkind\trepository\tconfigurations\tcomparison\nrb/x\tring buffers\t-\tlwrb (C)\tshown\n' > "$u/unit.tsv"
q='{"quote": "made up", "where": "README:1"}'
printf '{"schema": "vl-use/1", "config": "lwrb (C)", "concurrent_contexts": %s, "interrupts": %s, "modes": {"SPSC": %s}, "cores": {"1": %s}, "zero_copy": null, "boards": []}\n' "$q" "$q" "$q" "$q" \
    > "$u/configs/lwrb/use.json.in"
mkdir -p "$u/configs/lwrb" && mv "$u/configs/lwrb/use.json.in" "$u/configs/lwrb/use.json"
rec() {   # NAME CONTROL_ERRORS LWRB_ERRORS
    printf '{"board": "NUCLEO-G474RE", "mode": "single bytes (push/pop)", "smp": false, "libs": [{"name": "broken (negative control)", "isr_to_main": {"errors": 0}, "main_to_isr": {"errors": %s}}, {"name": "lwrb (C)", "isr_to_main": {"errors": %s}, "main_to_isr": {"errors": 0}}], "starved": []}\n' "$2" "$3" > "$c/$1"
}
rec a.json 5 0; rec b.json 0 0
printf 'run\tmode\trecord\n0\tsingle\ta.json\n1\tsingle\tb.json\n' > "$c/runs.tsv"; echo tools-v9.9 > "$c/tools.txt"
python3 -I "$H/write_configs.py" "$m" "$T/o" > /dev/null || { echo "FAIL write_configs on the made-up tree"; exit 1; }
f=$(find "$T/o" -path '*/configs/lwrb/results/isr-nucleo-g474re-SPSC-1c-2099-12-31-*.json')
if [ -n "$f" ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); v=d["values"]; sys.exit(0 if (v["runs"], v["errors"], d["tools"], d["records_in_release"]) == (1, 0, "tools-v9.9", True) else 1)' "$f"; then
    echo "ok   a placed campaign's records become the result file (1 valid run of 2: the control caught in one)"
else
    echo "FAIL no result file from the placed records, or not 1 valid run"; fails=$((fails + 1))
fi
echo "test_write_configs: $fails cases not as expected"; [ $fails = 0 ]
