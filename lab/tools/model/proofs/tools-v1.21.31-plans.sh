#!/bin/bash
# tools-v1.21.31-plans.sh: rb-plan.py's update plans, tools-v1.21.30's planner against the new one, for every library
# branch holding a ring buffer (libs/<lib>/rb/), each over its own branch's libs/<lib> and the tools tip's firmware
# (update mode, no adapter list, the lab's run archive read only). Expected: every plan byte-equal but diffstorm cb's,
# whose ISR group gains its flash location on the five boards with SRAM (the newest source per configuration and code
# location). Then the new planner's add mode for each, its bench adapters against the stored bench records' (printed).
# No board, no write outside B.
set -u
export LC_ALL=C
SRC=$HOME/vl-dev/newmodel; TW=${TW:-$HOME/vl-scratch/update/toolswt-a}; B=${1:-$HOME/vl-scratch/proof31/plans}
RUNS=${VL_LAB_RUNS:-$HOME/lab-runs}
mkdir -p "$B/fw" "$B/old" "$B/new" "$B/add" || exit 2
[ -d "$B/fw/firmware" ] || git -C "$SRC" archive refs/heads/tools firmware | tar -x -C "$B/fw" || exit 2
git -C "$SRC" show tools-v1.21.30:lab/tools/model/rb-plan.py > "$B/rb-plan-old.py" || exit 2
cp "$TW/lab/tools/model/rb-plan.py" "$B/rb-plan-new.py" || exit 2
n=0 same=0
for ref in $(git -C "$SRC" for-each-ref --format='%(refname)' 'refs/heads/lib/*'); do
    L=${ref#refs/heads/lib/}
    git -C "$SRC" ls-tree -d --name-only "$ref" "libs/$L/rb/" | grep -q . || continue
    D=$B/wt/$L; mkdir -p "$D"
    [ -d "$D/libs/$L" ] || git -C "$SRC" archive "$ref" "libs/$L" | tar -x -C "$D" || exit 2
    ln -sfn "$B/fw/firmware" "$D/firmware"
    python3 -I "$B/rb-plan-old.py" "$D" "$L" "" "$RUNS" "" > "$B/old/$L.txt" 2> "$B/old/$L.err"
    python3 -I "$B/rb-plan-new.py" "$D" "$L" "" "$RUNS" "" > "$B/new/$L.txt" 2> "$B/new/$L.err"
    n=$((n + 1))
    if cmp -s "$B/old/$L.txt" "$B/new/$L.txt"; then same=$((same + 1)); else echo "== $L: the plan changed"; diff "$B/old/$L.txt" "$B/new/$L.txt"; fi
    ADS=$(cat "$D"/libs/"$L"/*/*/frag/firmware/nrf5340-rb-bench/configs.txt 2>/dev/null | cut -f2 | awk '{print $1}' | grep '^adapter' | sort -u | paste -sd,)
    python3 -I "$B/rb-plan-new.py" "$D" "$L" "" "$RUNS" "$ADS" add > "$B/add/$L.txt" 2> "$B/add/$L.err"; rc=$?
    a=$(awk -F'\t' 'NF > 2 && $3 != "" {print $1, $3}' "$B/add/$L.txt" | sort); u=$(awk -F'\t' 'NF > 2 && $3 != "" {print $1, $3}' "$B/new/$L.txt" | sort)
    if [ $rc != 0 ]; then echo "add $L: refused: $(tail -n 1 "$B/add/$L.err")"
    elif [ "$a" = "$u" ]; then echo "add $L: bench adapters as the stored records'"
    else echo "add $L: bench adapters differ from the stored records' (stored | add):"; diff <(echo "$u") <(echo "$a") | grep '^[<>]' | sed 's/^/    /'; fi
done
echo "plans: $same of $n byte-equal"
