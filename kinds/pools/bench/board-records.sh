#!/bin/bash
# board-records.sh W LABBOARD FWBOARD OUT: the pools kind's records of one board's real runs (update.sh's records stage;
# the calling form of kinds/update.tsv.example, tools-v1.21.21). In MT (default W/m-LABBOARD: the measuring commit with
# both series built), over W/boards/LABBOARD/: the concurrency series by kinds/pools-isr/isrrecords.py in the toolchain
# image (its coverage needs objdump): isr-real (bundle 300, images build/v1) into OUT/records/pools-isr/FWBOARD/,
# isr301-real (bundle 301, images build/b301) into OUT/records/pools-isr/b301/FWBOARD/; the cost series by
# bench/poolrecords.py over cost-*-real into OUT/records/pools/FWBOARD/. As pool-allocator's and memx's records.sh did
# by hand (2026-12-17). Logs in OUT. Exit 0, or 2 when a tool failed.
set -u
[ $# = 4 ] || { sed -n '2,8p' "$0" >&2; exit 2; }
W=$1 LB=$2 FB=$3 OUT=$4
MT=${MT:-$W/m-$LB} O=$W/boards/$LB
IMG=$(sed -n 's/^IMG=//p' "$MT/kinds/pools/run.sh" | head -n 1 | tr -d '"')
bad=0
for IS in isr isr301; do
    [ -d "$O/$IS-real" ] || continue
    if [ $IS = isr ]; then ID=v1 D=pools-isr; else ID=b301 D=pools-isr/b301; fi
    mkdir -p "$OUT/records/$D" || exit 2
    T=$(mktemp -d "$OUT/.isr.XXXXXX") || exit 2
    podman run --rm --network none -v "$MT":/work:ro,Z -v "$O/$IS-real":/run:ro,Z -v "$T":/out:Z -w /work/kinds/pools-isr "$IMG" \
        python3 -I isrrecords.py --out /out --images "build/$ID" /run > "$OUT/$IS-$LB.log" 2>&1 || bad=1
    cp -a "$T/." "$OUT/records/$D/" && rm -rf -- "$T"
    echo "$LB $IS: $(grep -E 'records, ' "$OUT/$IS-$LB.log" | tail -n 1)"
done
mkdir -p "$OUT/records/pools" || exit 2
(cd "$MT/kinds/pools/bench" && python3 -I poolrecords.py --out "$OUT/records/pools" "$O"/cost-*-real) > "$OUT/cost-$LB.log" 2>&1 || bad=1
echo "$LB cost: $(tail -n 1 "$OUT/cost-$LB.log")"
exit $((bad * 2))
