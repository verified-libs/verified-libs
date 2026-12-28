#!/bin/bash
# test_pin_rule.sh REPO LIB_BRANCH BOARD: the rule of tools-v1.1 in isrverify.sh, timersverify.sh and costverify.sh (the
# owner's yes, 2026-12-07), on one library alone (it must have records of all three series on BOARD, e.g. lib/lwip):
#   1. its record, rebuilt from tools + it alone (another bundle, fewer pins than the record's): MATCH, with the bundle
#      (isr, timers) and the other libraries' pins reported;
#   2. the same record with other flash bytes (image_sha256 changed): DIFFERS;
#   3. the same tree without the library's own pin line in libs.lock: no MATCH (the check stops).
# Builds: two per script (cases 1 and 2 share one). Run from a checkout of tools; exit 1 if a case is not as expected.
set -u
[ $# = 3 ] || { sed -n '2,9p' "$0" >&2; exit 2; }
repo=$1; br=$2; board=$3
T=$(cd "$(dirname "$0")/../../.." && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/pinrule.XXXXXX") || exit 2
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
mkdir -p "$W/lib"; git -C "$repo" archive "$br" libs | tar -x -C "$W/lib"
mktree() { python3 -I -B "$T/lab/tools/model/join.py" "$1" "$T" "$W/lib" >/dev/null || exit 2; rm -rf "$1/.git"; }
mktree "$W/tree"
declare -A S=( [pools-isr]=kinds/pools-isr/bench/isrverify.sh [timers-isr]=kinds/timers/bench/timersverify.sh [timers]=kinds/timers/bench/costverify.sh )
# the libraries' copies a verify script may take (as lab/tools/image-ledger.py gives them): per kind
declare -A FROM=( [pools-isr]=${VL_POOLS_LIBS_FROM:-$HOME/vl-next/kind-pools} [timers-isr]=${VL_TIMERS_LIBS_FROM:-$HOME/vl-scratch/kind-timers-libs}
  [timers]=${VL_TIMERS_LIBS_FROM:-$HOME/vl-scratch/kind-timers-libs} )
declare -A LOCK=( [pools-isr]=kinds/pools/libs.lock [timers-isr]=kinds/timers/libs.lock [timers]=kinds/timers/libs.lock )
for series in pools-isr timers-isr timers; do
    # the library's own record (not a control's: a control sits first in a bundle and moves with nothing)
    rec=$(cd "$W/lib" && find libs -path "*/files/records/$series/*" -path "*/$board/*.json" | sed -E 's#^libs/[^/]+/(common|[^/]+/[^/]+)/files/##' | head -n 1)
    [ -n "$rec" ] || { bad "$series: no record of $br on $board"; continue; }
    d=$(dirname "$rec"); mod="$d/zz_$(basename "$rec")"
    python3 -I - "$W/tree/$rec" "$W/tree/$mod" <<'PY'
import json, sys
def z(o):
    if isinstance(o, dict): return {k: ('0' * 64 if k == 'image_sha256' else z(v)) for k, v in o.items()}
    if isinstance(o, list): return [z(v) for v in o]
    return o
json.dump(z(json.load(open(sys.argv[1]))), open(sys.argv[2], 'w'))
PY
    lf=${FROM[$series]}; [ -d "$lf" ] || lf=""
    out=$(cd "$W/tree" && VL_LIBS_FROM=$lf VL_TIMERS_LIBS_FROM=$lf VL_TREE=1 VL_REPO="$W/tree" bash "${S[$series]}" "$rec" "$mod" 2>&1)
    name="$(basename "$d")/$(basename "$rec" .json)"
    printf '%s\n' "$out" > "$W/out.txt"; line=$(python3 -I -B "$T/lab/tools/model/verifyline.py" "$W/out.txt" "$rec")   # the verdict with the notes under it, as one line
    case $series in
        timers) want="not in this tree" ;;
        *) want="the bundle differs" ;;
    esac
    [[ $line == *": MATCH"* && $line == *"$want"* ]] && ok "$series: alone, MATCH with \"$want\" reported" || bad "$series case 1: $line"
    # the copy's line: by its file name, or (costverify names a record by its adapter) a second line of the same name
    grep -q -E "(zz_$(basename "$rec" .json)|(^|/)$name): DIFFERS" <<<"$out" && ok "$series: other flash bytes, DIFFERS" || bad "$series case 2"
    rm -f "$W/tree/$mod"
    # case 3: the library's own pin line gone from the tree's lock file (the pin of the record that this tree has)
    rm -rf "$W/tree3"; mktree "$W/tree3"
    own=$(cd "$W/lib" && find libs -path "*/frag/${LOCK[$series]}" -exec cut -f2- {} \; | awk '{print $1}' | head -n 1)
    [ -n "$own" ] || { bad "$series case 3: no own pin line"; continue; }
    grep -v -E "^$own[[:space:]]" "$W/tree/${LOCK[$series]}" > "$W/tree3/${LOCK[$series]}"
    out3=$(cd "$W/tree3" && VL_LIBS_FROM=$lf VL_TIMERS_LIBS_FROM=$lf VL_TREE=1 VL_REPO="$W/tree3" bash "${S[$series]}" "$rec" 2>&1)
    grep -q -E "(^|/)$name: MATCH" <<<"$out3" && bad "$series case 3: MATCH without its own pin" || ok "$series: own pin $own gone, no MATCH"
done
[ "$fail" = 0 ] && rm -rf "${W:?}"
exit $fail
