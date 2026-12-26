#!/bin/bash
# board-records.sh W LABBOARD FWBOARD OUT: the timers kind's records of one board's real runs (update.sh's records
# stage; the calling form of kinds/update.tsv.example, tools-v1.21.21). In MT (default W/m-LABBOARD: the measuring
# commit with the kind's images built), over W/boards/LABBOARD/: the concurrency series by bench/records.py in the
# toolchain image (its coverage needs objdump), per run isr-real or isr-<N>-real (the bundle from the run's own
# bundle40N.json), into OUT/records/timers-isr/<N>/FWBOARD/; the board's sizes record by bench/costrecords.py sizes
# into OUT/records/timers/sizes/FWBOARD.json (shared: cut per configuration later); the cost series by
# bench/costrecords.py --sizes over cost-*-real into OUT/records/timers/FWBOARD/. As app_timer's records.sh did by hand
# (2026-12-19). KB_ADAPTERS (a comma list, the library's adapters; kind-boards.sh sets it, tools-v1.21.24): the sizes
# per configuration from the start instead, OUT/records/timers-sizes/FWBOARD/<adapter>.json (costrecords.py sizes
# --per-config), the board's record only in OUT/.sizes/ as the cost series' input, never placed. Logs in OUT. Exit 0,
# or 2 when a tool failed or found a problem.
set -u
[ $# = 4 ] || { sed -n '2,12p' "$0" >&2; exit 2; }
W=$1 LB=$2 FB=$3 OUT=$4
MT=${MT:-$W/m-$LB} O=$W/boards/$LB
K=$MT/kinds/timers
IMG=$(sed -n 's/^IMG=//p' "$K/run.sh" | head -n 1 | tr -d '"')
SZ=$OUT/records/timers/sizes; [ -n "${KB_ADAPTERS:-}" ] && SZ=$OUT/.sizes
mkdir -p "$OUT/records/timers-isr" "$OUT/records/timers" "$SZ" || exit 2
bad=0
for R in "$O"/isr-real "$O"/isr-[0-9]*-real; do
    [ -d "$R" ] || continue
    set -- "$R"/bundle40[0-9].json
    [ $# = 1 ] && [ -e "$1" ] || { echo "$LB: $R: not one bundle file"; exit 2; }
    IB=$(basename "$1" .json); IB=${IB#bundle}
    T=$(mktemp -d "$OUT/.isr.XXXXXX") || exit 2
    podman run --rm --network none -v "$MT":/work:ro,Z -v "$R":/run:ro,Z -v "$T":/out:Z -w /work/kinds/timers "$IMG" \
        python3 -I bench/records.py --out /out --images "build/b$IB" /run > "$OUT/isr-$LB-$IB.log" 2>&1 || bad=1
    cp -a "$T/." "$OUT/records/timers-isr/" && rm -rf -- "$T"
    echo "$LB isr $IB: $(tail -n 1 "$OUT/isr-$LB-$IB.log")"
done
(cd "$K" && python3 -I bench/costrecords.py sizes --out "$SZ" "build/c1/$FB") > "$OUT/sizes-$LB.log" 2>&1 || bad=1
echo "$LB sizes: $(tail -n 1 "$OUT/sizes-$LB.log")"
if [ -n "${KB_ADAPTERS:-}" ]; then
    (cd "$K" && python3 -I bench/costrecords.py sizes --out "$OUT/records/timers-sizes" --per-config "$KB_ADAPTERS" "build/c1/$FB") \
        > "$OUT/sizes-pc-$LB.log" 2>&1 || bad=1
    echo "$LB sizes per configuration: $(tail -n 1 "$OUT/sizes-pc-$LB.log")"
fi
(cd "$K" && python3 -I bench/costrecords.py --sizes "$SZ" --out "$OUT/records/timers" "$O"/cost-*-real) \
    > "$OUT/cost-$LB.log" 2>&1 || bad=1
echo "$LB cost: $(tail -n 1 "$OUT/cost-$LB.log")"
exit $((bad * 2))
