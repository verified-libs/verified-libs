#!/bin/bash
# test_write_configs_protobuf.sh TREE PROTOBUF_JSON [HELD_TREE]: write_configs.py --kind protobuf on a release tree with
# the protobuf units' use-read.tsv: (1) twice the same bytes; (2) the written use and result files are the tree's, byte
# for byte (same_as_tree.py; PROTOBUF_JSON is no longer read, kept for the callers); (3) that check is not blind: a
# changed cycle range, a changed host count, a missing and an extra result file, each in another configuration, are
# each reported; (4) with HELD_TREE (TREE with the held units' branches joined): the shown
# configurations' output is byte for byte the same, and every board result of a held unit comes from a held/ path.
# Usage from a tools checkout; exit 0: as expected.
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); [ $# -ge 2 ] && [ $# -le 3 ] || { sed -n '2,7p' "$0" >&2; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-configs-protobuf.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
tree=$1; pj=$2; held=${3:-}; fails=0
python3 -I "$H/write_configs.py" "$tree" "$T/a" --kind protobuf > "$T/a.txt" || { echo "FAIL first run"; exit 1; }
python3 -I "$H/write_configs.py" "$tree" "$T/b" --kind protobuf > "$T/b.txt" || { echo "FAIL second run"; exit 1; }
if diff -r "$T/a" "$T/b" > /dev/null && cmp -s "$T/a.txt" "$T/b.txt"; then
    echo "ok   the same bytes twice: $(cat "$T/a.txt")"
else
    echo "FAIL two runs differ"; fails=$((fails + 1))
fi
# (2) the writer's files are the tree's, byte for byte (same_as_tree.py; until 2026-12-14 a compare with the published
# page data through the pages' own code, which stopped running when that code changed)
if python3 -I "$H/same_as_tree.py" "$T/a" "$tree" protobuf > "$T/c.txt"; then
    echo "ok   $(tail -1 "$T/c.txt")"
else
    echo "FAIL the writer's files are not the tree's: $(tail -1 "$T/c.txt")"; head -n 5 "$T/c.txt" | sed 's/^/     /'; fails=$((fails + 1))
fi
cp -r "$T/a" "$T/n"
python3 -I - "$T/n" <<'EOF'
import glob, json, os, sys
d0 = sorted(glob.glob(sys.argv[1] + "/libs/*/protobuf/*/configs/*"))
f = sorted(glob.glob(d0[0] + "/results/cycles-*.json"))[0]; d = json.load(open(f))
c = d["values"]["on"]["reading"]["encode"]; c["raw"] = [c["raw"][0] + 5, c["raw"][1] + 5]; json.dump(d, open(f, "w"))
f = glob.glob(d0[1] + "/results/host-*.json")[0]; d = json.load(open(f)); d["values"]["sets"]["valid"]["cases"] += 1; json.dump(d, open(f, "w"))
os.remove(sorted(glob.glob(d0[2] + "/results/wire-*.json"))[0])
f = sorted(glob.glob(d0[3] + "/results/size-*.json"))[0]
d = dict(json.load(open(f)), test="speed"); json.dump(d, open(os.path.join(os.path.dirname(f), "speed-extra.json"), "w"))
EOF
# (3) the check is not blind: the planted faults against the writer's own files (a changed number, a missing and an
# extra result file)
python3 -I "$H/same_as_tree.py" "$T/n" "$T/a" protobuf > "$T/n.txt"; rc=$?
d=$(grep -c '^DIFFERS' "$T/n.txt"); m=$(grep -c '^GONE' "$T/n.txt"); u=$(grep -c '^NEW' "$T/n.txt")
if [ $rc = 1 ] && [ "$d" -ge 2 ] && [ "$m" -ge 1 ] && [ "$u" = 1 ]; then
    echo "ok   planted faults reported: $d differ, $m gone, $u new"
else
    echo "FAIL planted faults not all reported (exit $rc; $d differ, $m gone, $u new)"; fails=$((fails + 1))
fi
# (3c) tools-v1.18: a newer board run placed under its configuration (configs/<id>/records/protobuf-<date>/<board>.json
# with its tree's tools.txt) gives results of its own date and tools; the reference row takes it in place of the older one
tq=$T/tq; mkdir -p "$tq"; for e in "$tree"/*; do [ "$(basename "$e")" = libs ] || ln -s "$e" "$tq/"; done; cp -a "$tree/libs" "$tq/"
qd="$tq/libs/micropb-cpp/protobuf/micropb-cpp/configs/micropb-cpp/records/protobuf-2099-01-02"; mkdir -p "$qd"
python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1]))
for im in d["images"]: im["time"] = "2099-01-02" + im["time"][10:]
open(sys.argv[2], "w").write(json.dumps(d))' "$tree/records/protobuf/nrf5340/pb_micropb_cpp.json" "$qd/nrf5340.json"
echo tools-v9.13 > "$qd/tools.txt"
python3 -I "$H/write_configs.py" "$tq" "$T/q" --kind protobuf > /dev/null 2>&1 || { echo "FAIL write_configs with a placed protobuf record"; exit 1; }
f=$(find "$T/q" -path '*/configs/micropb-cpp/results/checks-nrf5340dk-none-1c-2099-01-02.json')
g=$(find "$T/q" -path '*/results/cycles-nrf5340dk-*' -path '*ref*' | head -1)
if [ -n "$f" ] && [ -n "$g" ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); r=json.load(open(sys.argv[2]))
p="libs/micropb-cpp/protobuf/micropb-cpp/configs/micropb-cpp/records/protobuf-2099-01-02/nrf5340.json"
sys.exit(0 if d["tools"] == "tools-v9.13" and not {"values", "source", "date", "baseline"} & set(r) else 1)' "$f" "$g"; then
    echo "ok   a newer protobuf run placed under its configuration: its own dated results and tools; the reference's stored result holds no values, source or date (the page makes its range from the records)"
else
    echo "FAIL the placed protobuf run ($f; $g)"; fails=$((fails + 1))
fi
# (3b) the claims (tools-v1.15): a point's quote, note and class rows become use.json's claims; a claim row without
# its class row stops the run
m=$T/m; mkdir -p "$m/libs/z/protobuf/z" "$m/kinds/protobuf"
printf '# unit\tkind\trepository\tconfigurations\tcomparison\nprotobuf/z\tprotobuf\t-\tpb_z\tshown\n' > "$m/libs/z/protobuf/z/unit.tsv"
printf 'pb_z  c  z  Z codec (C)\n' > "$m/kinds/protobuf/configs.txt"
printf 'pb_z\tclaim-M1\tits words\tR.md:1\npb_z\tclaim-M1-note\tours\tR.md\npb_z\tclaim-M1-class\tjudged\t-\npb_z\tclaim-V2-note\tnothing stated\t-\npb_z\tclaim-V2-class\tobserved\t-\n' > "$m/libs/z/protobuf/z/use-read.tsv"
python3 -I "$H/write_configs.py" "$m" "$T/mo" --kind protobuf > /dev/null 2>&1
a=$(python3 -I -c 'import json,sys; c=json.load(open(sys.argv[1]))["claims"]; print("ok" if c["M1"] == {"class": "judged", "quote": "its words", "where": "R.md:1", "note": {"text": "ours", "where": "R.md"}} and c["V2"] == {"class": "observed", "note": {"text": "nothing stated", "where": "-"}} else "bad")' "$T/mo/libs/z/protobuf/z/configs/z/use.json" 2>/dev/null)
printf 'pb_z\tclaim-M1\tits words\tR.md:1\n' > "$m/libs/z/protobuf/z/use-read.tsv"
python3 -I "$H/write_configs.py" "$m" "$T/mo2" --kind protobuf > "$T/m2.txt" 2>&1; b=$?
if [ "$a" = ok ] && [ $b != 0 ] && grep -q 'without their class row' "$T/m2.txt"; then
    echo "ok   the claims: quote, note and class into use.json; a claim row without its class row stops the run"
else
    echo "FAIL the claims ($a; rc $b: $(tail -1 "$T/m2.txt"))"; fails=$((fails + 1))
fi
if [ -n "$held" ]; then
    python3 -I "$H/write_configs.py" "$held" "$T/h" --kind protobuf > /dev/null || { echo "FAIL the held tree"; exit 1; }
    extra=$(cd "$T/h" && find libs -type f | sort | comm -13 <(cd "$T/a" && find libs -type f | sort) - | cut -d/ -f2 | sort -u)
    same=yes
    for l in $(cd "$T/a" && ls libs); do diff -r "$T/a/libs/$l" "$T/h/libs/$l" > /dev/null || same=no; done
    diff -r "$T/a/kinds" "$T/h/kinds" > /dev/null || same=no
    notheld=$(for l in $extra; do for f in $(find "$T/h/libs/$l" -path '*/results/*.json'); do
        python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); print("" if all("/held/" in s for s in d["source"]) else sys.argv[1])' "$f"; done; done | grep -c .)
    if [ -n "$extra" ] && [ $same = yes ] && [ "$notheld" = 0 ]; then
        echo "ok   the held units ($(echo $extra | wc -w) of them) written only from the tree that joins them; the shown output unchanged; their results from held/ paths"
    else
        echo "FAIL the held units' path (extra: $(echo $extra | wc -w); shown the same: $same; results not from held/: $notheld)"; fails=$((fails + 1))
    fi
fi
echo "test_write_configs_protobuf: $fails cases not as expected"; [ $fails = 0 ]
