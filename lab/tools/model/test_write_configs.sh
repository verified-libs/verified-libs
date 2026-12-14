#!/bin/bash
# test_write_configs.sh TREE [ARG...]: write_configs.py (1) run twice on a release tree (ARG: its --contract/--genmc
# inputs) gives the same bytes and writes at least one configuration; (2) a campaign's records placed under a
# configuration (configs/<id>/records/<campaign>/, as place_records.sh puts them) become its result file with no other
# step: a made-up tree of one configuration and two made-up ISR records (one run caught by the control, one not);
# (3) a configuration declared before it is measured (tools-v1.8: use-read.tsv alone, with cores-2, zero-copy and boards
# rows) gets its use file with those, and the library and "own" of its unit's other configuration; (4) a variant;
# (5) a note row (tools-v1.10); (6) one display name per unit, unit.tsv's sixth column (tools-v1.10); (7) a
# release-style tree holding a variant's use file (tools-v1.10.1); (8) the order check's words (tools-v1.10.2).
# Usage from a tools checkout; exit 0: as expected.
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); R=$(cd "$H/../../.." && pwd); [ $# -ge 1 ] || { sed -n '2,6p' "$0" >&2; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-configs.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
tree=$1; shift; fails=0
python3 -I "$H/write_configs.py" "$tree" "$T/a" "$@" > "$T/a.txt" || { echo "FAIL first run"; exit 1; }
python3 -I "$H/write_configs.py" "$tree" "$T/b" "$@" > "$T/b.txt" || { echo "FAIL second run"; exit 1; }
# the configurations it found (written, or read where the tree holds their use files already, as a release tree does)
n=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["configurations"])' "$T/a.txt")
if diff -r "$T/a" "$T/b" > /dev/null && cmp -s "$T/a.txt" "$T/b.txt" && [ "$n" -gt 0 ]; then
    echo "ok   the same bytes twice, $n configurations, $(find "$T/a" -path '*/results/*' | wc -l) results"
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
# (2b) tools-v1.17: the same campaign with its records' ledger lines: the result names the ledger's tools, not tools.txt
mkdir -p "$m/records/ledger/libs/x/rb"
for r in a b; do printf 'libs/x/rb/x/configs/lwrb/records/overnight-20991231T000000Z-nucleo-g474re/%s.json\t-\t-\t-\ttools-v9.10\tMATCH\tsame\t1\t2099-12-31\n' $r; done > "$m/records/ledger/libs/x/rb/x.tsv"
python3 -I "$H/write_configs.py" "$m" "$T/o2" > /dev/null || { echo "FAIL write_configs with the ledger lines"; exit 1; }
f=$(find "$T/o2" -path '*/configs/lwrb/results/isr-nucleo-g474re-SPSC-1c-2099-12-31-*.json')
if [ -n "$f" ] && python3 -I -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))["tools"] == "tools-v9.10" else 1)' "$f"; then
    echo "ok   a placed campaign's result names its records' ledger tools when they have lines"
else
    echo "FAIL the result does not name the ledger's tools"; fails=$((fails + 1))
fi
rm -r "$m/records"
# (2c) tools-v1.17: a size record of the size step (records/rb-size/<board>/<adapter>.json) becomes the configuration's
# size result on that board, naming the tools it is tested on (built_as) and the step's (measured_by); one not on
# the core (available: false) gives none
mkdir -p "$m/records/rb-size/stm32g474" "$m/records/rb-size/samd20"
printf '{"schema": "rb-size/1", "name": "lwrb (C)", "time": "2099-12-30T00:00:00Z", "built_as": "tools-v9.8", "measured_by": "tools-v9.9", "values": {"flash": 300, "ram": 200, "heap": false, "available": true}}\n' > "$m/records/rb-size/stm32g474/adapter_lwrb.json"
printf '{"schema": "rb-size/1", "name": "lwrb (C)", "time": "2099-12-30T00:00:00Z", "built_as": "tools-v9.8", "measured_by": "tools-v9.9", "values": {"flash": 4, "ram": 0, "heap": false, "available": false}}\n' > "$m/records/rb-size/samd20/adapter_lwrb.json"
python3 -I "$H/write_configs.py" "$m" "$T/o3" > /dev/null || { echo "FAIL write_configs with a size record"; exit 1; }
f=$(find "$T/o3" -path '*/configs/lwrb/results/size-nucleo-g474re-none-1c-2099-12-30.json')
g=$(find "$T/o3" -path '*/configs/lwrb/results/size-sam-d20-xpro-*')
if [ -n "$f" ] && [ -z "$g" ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if (d["values"], d["tools"], d["measured_by"]) == ({"flash": 300, "ram": 200, "heap": False}, "tools-v9.8", "tools-v9.9") else 1)' "$f"; then
    echo "ok   a size record of the size step: the size result with its tools (built as, measured by); none where not on the core"
else
    echo "FAIL the size step's record: no or wrong size result ($f; $g)"; fails=$((fails + 1))
fi
rm -r "$m/records"
# (2d) tools-v1.17.1: the same size record placed under its configuration (configs/<id>/records/rb-size/<board>.json)
mkdir -p "$u/configs/lwrb/records/rb-size"
printf '{"schema": "rb-size/1", "name": "lwrb (C)", "time": "2099-12-29T00:00:00Z", "built_as": "tools-v9.7", "measured_by": "tools-v9.9", "values": {"flash": 310, "ram": 210, "heap": true, "available": true}}\n' > "$u/configs/lwrb/records/rb-size/stm32h723.json"
python3 -I "$H/write_configs.py" "$m" "$T/o4" > /dev/null || { echo "FAIL write_configs with a placed size record"; exit 1; }
f=$(find "$T/o4" -path '*/configs/lwrb/results/size-nucleo-h723zg-none-1c-2099-12-29.json')
if [ -n "$f" ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if (d["values"], d["tools"], d["source"]) == ({"flash": 310, "ram": 210, "heap": True}, "tools-v9.7", ["libs/x/rb/x/configs/lwrb/records/rb-size/stm32h723.json"]) else 1)' "$f"; then
    echo "ok   a size record placed under its configuration: the size result on its board, its source that path"
else
    echo "FAIL the placed size record: no or wrong size result ($f)"; fails=$((fails + 1))
fi
rm -r "$u/configs/lwrb/records/rb-size"
# (2d2) tools-v1.18.2: a newer size record placed beside it (configs/<id>/records/rb-size-<date>/<board>.json) gives
# its own size result of its own date; the older one's result is still written
mkdir -p "$u/configs/lwrb/records/rb-size" "$u/configs/lwrb/records/rb-size-2099-12-31"
printf '{"schema": "rb-size/1", "name": "lwrb (C)", "time": "2099-12-29T00:00:00Z", "built_as": "tools-v9.7", "measured_by": "tools-v9.9", "values": {"flash": 310, "ram": 210, "heap": true, "available": true}}\n' > "$u/configs/lwrb/records/rb-size/stm32h723.json"
printf '{"schema": "rb-size/1", "name": "lwrb (C)", "time": "2099-12-31T00:00:00Z", "built_as": "tools-v9.10", "measured_by": "tools-v9.10", "values": {"flash": 312, "ram": 210, "heap": true, "available": true}}\n' > "$u/configs/lwrb/records/rb-size-2099-12-31/stm32h723.json"
python3 -I "$H/write_configs.py" "$m" "$T/o4b" > /dev/null || { echo "FAIL write_configs with a dated placed size record"; exit 1; }
f=$(find "$T/o4b" -path '*/configs/lwrb/results/size-nucleo-h723zg-none-1c-2099-12-31.json')
g=$(find "$T/o4b" -path '*/configs/lwrb/results/size-nucleo-h723zg-none-1c-2099-12-29.json')
if [ -n "$f" ] && [ -n "$g" ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if (d["values"], d["tools"], d["measured_by"], d["source"]) == ({"flash": 312, "ram": 210, "heap": True}, "tools-v9.10", "tools-v9.10", ["libs/x/rb/x/configs/lwrb/records/rb-size-2099-12-31/stm32h723.json"]) else 1)' "$f"; then
    echo "ok   a newer size record placed beside the older: its own dated size result, the older one's kept"
else
    echo "FAIL the dated placed size record: no or wrong size result ($f; $g)"; fails=$((fails + 1))
fi
rm -r "$u/configs/lwrb/records/rb-size" "$u/configs/lwrb/records/rb-size-2099-12-31"
# (2e) tools-v1.18: a newer bench run placed under its configuration (configs/<id>/records/bench-v2-<date>/<board>.json
# with the tools.txt of its tree) gives a speed result of its own date and tools
pd="$u/configs/lwrb/records/bench-v2-2099-01-02"; mkdir -p "$pd"
python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1]))
for im in d["images"]:
    for r in im["runs"]: r["time"] = "2099-01-02" + r["time"][10:]
open(sys.argv[2], "w").write(json.dumps(d))' "$tree/records/bench-v2/nrf5340/adapter_lwrb.json" "$pd/nrf5340.json"
echo tools-v9.11 > "$pd/tools.txt"
python3 -I "$H/write_configs.py" "$m" "$T/o5" > /dev/null || { echo "FAIL write_configs with a placed bench record"; exit 1; }
f=$(find "$T/o5" -path '*/configs/lwrb/results/speed-nrf5340dk-none-1c-2099-01-02.json')
if [ -n "$f" ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d["tools"] == "tools-v9.11" and d["source"] == ["libs/x/rb/x/configs/lwrb/records/bench-v2-2099-01-02/nrf5340.json"] else 1)' "$f"; then
    echo "ok   a newer bench run placed under its configuration: a speed result of its own date, its tree's tools"
else
    echo "FAIL the placed bench run: no or wrong speed result ($f)"; fails=$((fails + 1))
fi
rm -r "$u/configs/lwrb/records/bench-v2-2099-01-02"
# (3) a made-up unit: one measured configuration with page entries, one declared from use-read.tsv alone
d=$T/d; u=$d/libs/y/rb/y; mkdir -p "$u/page" "$d/firmware" && ln -s "$R/firmware/nrf5340-rb-stress" "$d/firmware/nrf5340-rb-stress"
printf '# unit\tkind\trepository\tconfigurations\tcomparison\nrb/y\tring buffers\t-\tq (C++);q, two cores (C++)\tshown\n' > "$u/unit.tsv"
printf '{"schema": "vl-page-frag/1", "entries": [["000010", "q (C++)", {"library": "Q lib"}]]}\n' > "$u/page/capabilities.json"
printf '{"schema": "vl-page-frag/1", "entries": [["000010", "q (C++)", {"own": true}]]}\n' > "$u/page/meta.json"
printf '# made up\nq, two cores (C++)\tconcurrent_contexts\tsaid\tR:1\nq, two cores (C++)\tcores-2\ttwo\tR:2\nq, two cores (C++)\tzero-copy\tzc\tR:3\nq, two cores (C++)\tboards\tpico2\tone board\n' > "$u/use-read.tsv"
python3 -I "$H/write_configs.py" "$d" "$T/p" > /dev/null || { echo "FAIL write_configs on the made-up declared unit"; exit 1; }
if python3 -I -c 'import json,sys; u=json.load(open(sys.argv[1]))
ok = (u["library"], u["own"], list(u["cores"]), u["cores"]["2"]["quote"], u["zero_copy"]["quote"],
      [b["id"] for b in u["boards"] if "why" not in b], {b.get("why") for b in u["boards"] if "why" in b}) == \
     ("Q lib", True, ["2"], "two", "zc", ["pico2"], {"one board"})
sys.exit(0 if ok else 1)' "$T/p/libs/y/rb/y/configs/q-two-cores/use.json"; then
    echo "ok   a configuration declared before it is measured: cores, zero-copy and boards as read, library and own of its unit"
else
    echo "FAIL the declared configuration's use file"; fails=$((fails + 1))
fi
# (4) a variant (use-read "base"): its base's declaring statements, its own interrupts-not replacing the base's interrupts
printf 'q, small (C++)\tbase\tq, two cores (C++)\t-\nq, small (C++)\tinterrupts-not\tspins\tR:9\nq, small (C++)\tboards\tpico2,nrf5340dk\tsome\n' >> "$u/use-read.tsv"
sed -i 's/q, two cores (C++)\tshown/q, two cores (C++);q, small (C++)\tshown/' "$u/unit.tsv"
python3 -I "$H/write_configs.py" "$d" "$T/v" > /dev/null || { echo "FAIL write_configs with a variant"; exit 1; }
if python3 -I -c 'import json,sys; v=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
ok = all(v[k] == b[k] for k in ("concurrent_contexts", "modes", "cores", "zero_copy")) and v["interrupts"] is None \
     and v["interrupts_not"]["quote"] == "spins" and b["interrupts"] is not None
sys.exit(0 if ok else 1)' "$T/v/libs/y/rb/y/configs/q-small/use.json" "$T/v/libs/y/rb/y/configs/q-two-cores/use.json"; then
    echo "ok   a variant takes its base's declaring statements; what it reads itself replaces them"
else
    echo "FAIL the variant's use file"; fails=$((fails + 1))
fi
# (5) a note read into use-read.tsv (tools-v1.10): written into the use file's notes as text and place; not inherited
printf 'q, two cores (C++)\tnote\tmoves one region\tadapter.cpp:7\n' >> "$u/use-read.tsv"
python3 -I "$H/write_configs.py" "$d" "$T/n" > /dev/null || { echo "FAIL write_configs with a note"; exit 1; }
if python3 -I -c 'import json,sys; b=json.load(open(sys.argv[1])); v=json.load(open(sys.argv[2]))
sys.exit(0 if b.get("notes") == [{"text": "moves one region", "where": "adapter.cpp:7"}] and "notes" not in v else 1)' \
    "$T/n/libs/y/rb/y/configs/q-two-cores/use.json" "$T/n/libs/y/rb/y/configs/q-small/use.json"; then
    echo "ok   a note from use-read.tsv: in the use file's notes, as text and place; a variant does not take it"
else
    echo "FAIL the note in the use file"; fails=$((fails + 1))
fi
# (6) one display name per unit (tools-v1.10): a hand use file naming the library otherwise stops the run; unit.tsv's
# sixth column names it, every configuration takes it, and a hand file must carry it
# (on "q (C++)", which has no use-read.tsv rows: only such a configuration keeps a use file the tree holds, tools-v1.10.1)
printf '{"schema": "vl-use/1", "config": "q (C++)", "library": "y-dir", "concurrent_contexts": null, "interrupts": null, "modes": {}, "cores": {}, "zero_copy": null, "boards": []}\n' > "$T/hand.json"
mkdir -p "$u/configs/q" && cp "$T/hand.json" "$u/configs/q/use.json"
if ! python3 -I "$H/write_configs.py" "$d" "$T/u1" > /dev/null 2>&1; then a=ok; else a=FAIL; fi
sed -i 's/\tshown$/\tshown\tY lib/' "$u/unit.tsv"
if ! python3 -I "$H/write_configs.py" "$d" "$T/u2" > /dev/null 2>&1; then b=ok; else b=FAIL; fi   # the hand file still says y-dir
sed -i 's/"library": "y-dir"/"library": "Y lib"/' "$u/configs/q/use.json"
python3 -I "$H/write_configs.py" "$d" "$T/u3" > /dev/null 2>&1
c=$(python3 -I -c 'import json,glob,sys; fs=glob.glob(sys.argv[1] + "/libs/y/rb/y/configs/*/use.json"); print("ok" if fs and all(json.load(open(f))["library"] == "Y lib" for f in fs) else "FAIL")' "$T/u3")
if [ $a$b$c = okokok ]; then
    echo "ok   one display name per unit: two names stop the run; unit.tsv's sixth column names it for every configuration"
else
    echo "FAIL one display name per unit ($a $b $c)"; fails=$((fails + 1))
fi
# (7) a release-style tree (tools-v1.10.1): every configuration's use file in the tree, a variant's among them; a
# configuration with use-read.tsv rows is written from them all the same, so the output is the one from the tree without
# them (the hand-written one, with no rows, is kept as it is)
for f in $(cd "$T/u3" && find libs -path '*/configs/*/use.json'); do mkdir -p "$d/$(dirname "$f")"; cp "$T/u3/$f" "$d/$f"; done
python3 -I "$H/write_configs.py" "$d" "$T/u4" > "$T/u4.txt" 2>&1
if [ -f "$d/libs/y/rb/y/configs/q-small/use.json" ] && diff -r "$T/u3" "$T/u4" > /dev/null; then
    echo "ok   a release-style tree that holds every use file, a variant's among them, gives the same output as without them"
else
    echo "FAIL a release-style tree with a variant's use file ($(tail -1 "$T/u4.txt"))"; fails=$((fails + 1))
fi
# (8) the order check's words (tools-v1.10.2): from the mode, the cores and SEQ_CHECK, each true for the record
if python3 -I -c 'import importlib.util as u, sys
s = u.spec_from_file_location("wc", sys.argv[1]); w = u.module_from_spec(s); s.loader.exec_module(w)
want = {("MPSC", 1, False): "exact successor per producer (7-bit sequence)",
        ("MPSC", 1, True): "exact successor per producer (7-bit sequence)",
        ("MPSC", 2, False): "exact successor per producer (7-bit sequence)",
        ("SPMC", 1, False): "increasing per consumer (8-bit window)", ("SPMC", 1, True): "exact",
        ("SPMC", 2, False): "none: counts per value only", ("MPMC", 2, False): "none: multiset only"}
sys.exit(0 if all(w.order_check(*k) == v for k, v in want.items()) else 1)' "$H/write_configs.py"; then
    echo "ok   the order check named from mode, cores and SEQ_CHECK (MPSC successor, SPMC window, exact or counts, MPMC multiset)"
else
    echo "FAIL the order check's words"; fails=$((fails + 1))
fi
# (9) two configurations of one slug in two units ("lwrb (C)" in x, "lwrb (C++)" in y), each a size record of the same
# board and day: both results written, each in its own unit (until 2026-12-14 the test for an existing result looked in
# the previous result's unit, and stopped here); a second size record of that day in y stops the writer, naming y's file
n=$T/n; mkdir -p "$n/firmware" && ln -s "$R/firmware/nrf5340-rb-stress" "$n/firmware/nrf5340-rb-stress"
for x in "x:lwrb (C)" "y:lwrb (C++)"; do
    un=${x%%:*}; nm=${x#*:}; uu=$n/libs/$un/rb/$un; mkdir -p "$uu/configs/lwrb/records/rb-size"
    printf '# unit\tkind\trepository\tconfigurations\tcomparison\nrb/%s\tring buffers\t-\t%s\tshown\n' "$un" "$nm" > "$uu/unit.tsv"
    printf '{"schema": "vl-use/1", "config": "%s", "concurrent_contexts": %s, "interrupts": %s, "modes": {"SPSC": %s}, "cores": {"1": %s}, "zero_copy": null, "boards": []}\n' "$nm" "$q" "$q" "$q" "$q" > "$uu/configs/lwrb/use.json"
    printf '{"schema": "rb-size/1", "name": "%s", "time": "2099-12-31T00:00:00Z", "built_as": "tools-v9.9", "measured_by": "tools-v9.9", "values": {"available": true, "flash": 100, "ram": 10, "heap": false}}\n' "$nm" > "$uu/configs/lwrb/records/rb-size/stm32g474.json"
done
r9=$(python3 -I "$H/write_configs.py" "$n" "$T/n9" 2>&1); rc9=$?
if [ $rc9 = 0 ] && [ -f "$T/n9/libs/x/rb/x/configs/lwrb/results/size-nucleo-g474re-none-1c-2099-12-31.json" ] \
     && [ -f "$T/n9/libs/y/rb/y/configs/lwrb/results/size-nucleo-g474re-none-1c-2099-12-31.json" ]; then
    echo "ok   one slug in two units, the same result name: both written, each in its own unit"
else
    echo "FAIL one slug in two units: rc $rc9, $(tail -1 <<<"$r9")"; fails=$((fails + 1))
fi
mkdir -p "$n/libs/y/rb/y/configs/lwrb/records/rb-size-2099-12-31" && cp "$n/libs/y/rb/y/configs/lwrb/records/rb-size/stm32g474.json" "$n/libs/y/rb/y/configs/lwrb/records/rb-size-2099-12-31/"
r9=$(python3 -I "$H/write_configs.py" "$n" "$T/n9b" 2>&1); rc9=$?
if [ $rc9 != 0 ] && grep -q "two results for libs/y/rb/y/configs/lwrb/results/size-nucleo-g474re-none-1c-2099-12-31.json" <<<"$r9"; then
    echo "ok   two size records of one day in one unit: the writer stops, naming that unit's file"
else
    echo "FAIL a same-day second size record: rc $rc9, $(tail -1 <<<"$r9")"; fails=$((fails + 1))
fi
echo "test_write_configs: $fails cases not as expected"; [ $fails = 0 ]
