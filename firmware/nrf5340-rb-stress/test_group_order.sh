#!/bin/bash
# A test of the smokes' reverse group order (2026-12-01, the reviewer's ruling; a host fix): overnight.sh and
# ../rb-mp-stress/campaign.sh list their run order with DRY_LIST=1 (no board, no build, HOME in a scratch directory
# so that nothing lands in ~/lab-runs), and:
#   - by default the order is the campaigns' own: overnight.sh's flash group, then SRAM (rotation order within a
#     group, the 17 entries once); campaign.sh's flash half, then SRAM (HALF_RUNS);
#   - GROUP_ORDER=reverse gives the same runs with the groups swapped: SRAM first, flash last, so a smoke ends on the
#     bundle its campaign starts with;
#   - the SAM D20 (no SRAM image) runs everything from flash either way.
# Usage: bash test_group_order.sh    exit 0: as expected
set -uo pipefail
cd "$(dirname "$0")"
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-group-order.XXXXXX"); trap 'rm -rf "$T"' EXIT
fails=0
list() {   # SCRIPT BOARD [ENV...]: the order.tsv of a dry listing
    local script=$1 board=$2; shift 2
    local h=$T/home-$RANDOM; mkdir -p "$h/vl-dev" "$h/lab-runs"
    (cd "$(dirname "$script")" && env HOME="$h" BOARD="$board" DRY_LIST=1 "$@" bash "$(basename "$script")" 1 > /dev/null 2>&1)
    cat "$h"/lab-runs/*/order.tsv 2>/dev/null
}
check() {   # NAME COND
    if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fails=$((fails + 1)); fi
}
codes() { awk -F'\t' '{print $NF}' | uniq | paste -sd' '; }
# overnight.sh, one flag set, one pass (17 entries)
for b in nucleo-g474re sam-d20-xpro; do
    d=$(list ./overnight.sh $b MAX_RUNS=17)
    r=$(list ./overnight.sh $b MAX_RUNS=17 GROUP_ORDER=reverse)
    want_d="flash sram"; want_r="sram flash"; [ $b = sam-d20-xpro ] && { want_d=flash; want_r=flash; }
    check "overnight.sh $b default: 17 runs, groups '$want_d'" '[ "$(grep -c . <<<"$d")" = 17 ] && [ "$(codes <<<"$d")" = "$want_d" ]'
    check "overnight.sh $b reverse: groups '$want_r'" '[ "$(codes <<<"$r")" = "$want_r" ]'
    check "overnight.sh $b: the same 17 runs in both orders" \
        '[ "$(cut -f2- <<<"$d" | sort)" = "$(cut -f2- <<<"$r" | sort)" ]'
    # within a group the rotation's order is kept
    check "overnight.sh $b: each group in rotation order in both" \
        '[ "$(awk -F"\t" "\$4==\"flash\"" <<<"$d" | cut -f2-)" = "$(awk -F"\t" "\$4==\"flash\"" <<<"$r" | cut -f2-)" ]'
done
# campaign.sh, 16 runs, the code switching after 8 (HALF_RUNS)
for b in nucleo-g474re sam-d20-xpro; do
    d=$(list ../rb-mp-stress/campaign.sh $b MAX_RUNS=16 HALF_RUNS=8)
    r=$(list ../rb-mp-stress/campaign.sh $b MAX_RUNS=16 HALF_RUNS=8 GROUP_ORDER=reverse)
    want_d="flash sram"; want_r="sram flash"; [ $b = sam-d20-xpro ] && { want_d=flash; want_r=flash; }
    check "campaign.sh $b default: 16 runs, '$want_d'" '[ "$(grep -c . <<<"$d")" = 16 ] && [ "$(codes <<<"$d")" = "$want_d" ]'
    check "campaign.sh $b reverse: '$want_r', the same modes and rates" \
        '[ "$(codes <<<"$r")" = "$want_r" ] && [ "$(cut -f2,3 <<<"$d")" = "$(cut -f2,3 <<<"$r")" ]'
done
# without HALF_RUNS campaign.sh keeps its time-based half (a dry listing within the first half: flash only)
d=$(list ../rb-mp-stress/campaign.sh nucleo-g474re MAX_RUNS=8)
check "campaign.sh without HALF_RUNS: the time-based half as before (flash in the first half)" '[ "$(codes <<<"$d")" = flash ]'
echo "$fails cases not as expected"
[ $fails = 0 ]
