#!/bin/bash
# rb-place.sh W WT LIB MT: the ring buffers' placer (kinds/rb/update.tsv; tools-v1.21.25, moved verbatim from update.sh's
# place stage, its variables now arguments): into the library's worktree WT, from W/boards/<labboard>/ and W/host/: the
# real ISR and MP campaigns' records as overnight.sh and campaign.sh placed them (RECORDS_TO: the tree's layout), each
# bench record under its configuration in bench-v2-<the date of its first run>/<fwboard>.json with tools.txt (MT, the
# measuring tree's tools tag) beside it, each size record in rb-size-<today>/<fwboard>.json. Exit 0; 2 a failure ("update:
# ..." as update.sh's die).
set -u
export LC_ALL=C
[ $# = 4 ] || { sed -n '2,7p' "$0" >&2; exit 2; }
W=$1 WT=$2 LIB=$3 MT=$4
die() { echo "update: $*" >&2; exit 2; }
    D=$(date -u +%F)
    for r in "$W"/boards/*/; do LB=$(basename "$r")
        # the real campaigns' records, as overnight.sh placed them (RECORDS_TO, place_records.sh): the tree's layout
        for cf in "$r"isr/*-real "$r"mp/*-real; do [ -d "$cf/lib_$LIB/libs" ] || continue   # ISR and MP (campaign.sh: RECORDS_TO too)
            cp -a "$cf/lib_$LIB/libs/." "$WT/libs/" || die "placing $cf"
        done
    done
    # a configuration's directory for an adapter: its configs.txt line's name is the use file's "config"
    cfgdir() { python3 -I - "$WT" "$LIB" "$1" <<'PY'
import glob, json, os, sys
wt, lib, ad = sys.argv[1:]
name = None
for f in glob.glob(os.path.join(wt, "libs", lib, "*", "*", "frag", "firmware", "nrf5340-rb-bench", "configs.txt")):
    for l in open(f):
        c = l.split("\t", 1)[-1].split(None, 2)
        if len(c) == 3 and c[0] == ad: name = c[2].strip()
for u in glob.glob(os.path.join(wt, "libs", lib, "*", "*", "configs", "*", "use.json")):
    if name and json.load(open(u)).get("config") == name: print(os.path.dirname(u)); break
PY
    }
    for r in "$W"/boards/*/; do
        for rb in "$r"rb-records/*/*.json; do [ -f "$rb" ] || continue
            ad=$(basename "$rb" .json); fb=$(basename "$(dirname "$rb")"); cfg=$(cfgdir "$ad")
            [ -n "$cfg" ] || die "no configuration for $ad"
            RD=$(python3 -I -c "import json,sys; d=json.load(open(sys.argv[1])); print(d['images'][0]['runs'][0]['time'][:10])" "$rb" 2>/dev/null || echo "$D")
            mkdir -p "$cfg/records/bench-v2-$RD"; cp "$rb" "$cfg/records/bench-v2-$RD/$fb.json"
            echo "$MT" > "$cfg/records/bench-v2-$RD/tools.txt"   # the writers' placed_tools(): the tools the run's tree had
        done
    done
    for s in "$W"/host/size/*/*.json; do [ -f "$s" ] || continue
        ad=$(basename "$s" .json); b=$(basename "$(dirname "$s")"); cfg=$(cfgdir "$ad")
        [ -n "$cfg" ] || die "no configuration for $ad"
        mkdir -p "$cfg/records/rb-size-$D"; cp "$s" "$cfg/records/rb-size-$D/$b.json"
    done
