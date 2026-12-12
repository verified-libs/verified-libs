#!/bin/bash
# test_write_configs_protobuf.sh TREE PROTOBUF_JSON [HELD_TREE]: write_configs.py --kind protobuf on a release tree with
# the protobuf units' use-read.tsv: (1) twice the same bytes; (2) compare_protobuf.py finds every value of
# PROTOBUF_JSON (the published site/data/protobuf.json of the same release) in the output, no result file unused;
# (3) the compare is not blind: a changed cycle range, a changed host count, a missing and an extra result file, each in
# another configuration, are each reported; (4) with HELD_TREE (TREE with the held units' branches joined): the shown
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
if python3 -I "$H/compare_protobuf.py" "$tree" "$T/a" "$pj" > "$T/c.txt"; then
    echo "ok   $(tail -1 "$T/c.txt")"
else
    echo "FAIL the compare: $(tail -1 "$T/c.txt")"; fails=$((fails + 1))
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
python3 -I "$H/compare_protobuf.py" "$tree" "$T/n" "$pj" > "$T/n.txt"; rc=$?
d=$(grep -c '^DIFFERS' "$T/n.txt"); m=$(grep -c '^MISSING' "$T/n.txt"); u=$(grep -c '^UNUSED' "$T/n.txt")
if [ $rc = 1 ] && [ "$d" -ge 2 ] && [ "$m" -ge 1 ] && [ "$u" = 1 ]; then
    echo "ok   planted faults reported: $d differ, $m missing, $u unused"
else
    echo "FAIL planted faults not all reported (exit $rc; $d differ, $m missing, $u unused)"; fails=$((fails + 1))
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
