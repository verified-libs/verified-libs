#!/bin/bash
# The check after a smoke job of the Protocol Buffers kind (lab/plans/2026-11-29-protobuf-kind.md, step C), as the timers
# kind's smoke-cost.sh: records made from the smoke's run directory, outside the repository, with pbrecords.py --smoke,
# from the build the job ran (build/p1/<board>, in this worktree: its sizes-p1.json) and step A's verdicts
# (bench/expected-sets.json). Every run is judged (pbrecords.py): the timed sets complete, timed_err 0, the four sets'
# bits of M1 and M2 as step A's, the read check as the host run's, no guard broken; control 1 caught by the read check
# (2), control 2 by a guard in the capacity set. Each record must be of mode "smoke", with option registers and sizes.
#   bash kinds/protobuf/bench/smoke-pb.sh RUNDIR RUNS [series]   (RUNS: the run files the job wrote; "series": a
#   full job's runs, judged the same way, every message, each record of mode "series")
# Exit 0: as expected ("..., <n> keys outside, flagged" when pbrecords.py flags the Pico 2's cache-on keys). The records
# it makes are deleted at the end.
set -euo pipefail
cd "$(dirname "$0")/.."
D=$(cd "${1:?run directory}" && pwd)
want=${2:?the number of runs}
mode=${3:-smoke}
case $mode in smoke) flag=--smoke; what="of a smoke" ;; series) flag=""; what="of the series" ;; *) echo "mode smoke or series"; exit 2 ;; esac
board=$(jq -r .board "$D/build.json")
T=$(mktemp -d "$HOME/vl-scratch/vl-protobuf-smoke.XXXXXX")
trap 'rm -rf "${T:?}"' EXIT
[ "$(jq -r .bench_commit "$D/build.json")" = "$(jq -r .bench_commit "build/p1/$board/build.json")" ] \
    || { echo "FAIL: the run directory is not of the build in build/p1/$board"; exit 1; }
python3 -I bench/pbrecords.py $flag --sizes "build/p1/$board/sizes-p1.json" --expected bench/expected-sets.json \
    --out "$T/rec" "$D" | tee "$T/check.txt"
grep -qE "^[0-9]+ records $what from $want runs, 0 runs with a problem" "$T/check.txt" \
    || { echo "FAIL: not $want $mode runs without a problem"; exit 1; }
# every record pbrecords.py wrote: the shown ones in rec/<board>/, a held configuration's in rec/held/<board>/ (since the
# held configurations were set apart); as many as it counted, so that no record goes unchecked
n=$(grep -oE "^[0-9]+ records $what" "$T/check.txt" | awk '{print $1}')
recs=$( { find "$T/rec/$board" "$T/rec/held/$board" -maxdepth 1 -name 'pb_*.json' 2>/dev/null || true; } | sort)   # either may be missing
[ "$(grep -c . <<<"$recs")" = "$n" ] || { echo "FAIL: $n records counted, $(grep -c . <<<"$recs") found under rec/$board and rec/held/$board"; exit 1; }
for f in $recs; do
    jq -e --arg m "$mode" '.mode == $m and .schema == "protobuf-bench/1" and (.option_registers | length) > 0
           and .sizes.flash_bytes > 0 and (.images | length) > 0
           and ([.images[] | .cycles | length] | min) > 0' "$f" >/dev/null \
        || { echo "FAIL: $f: not a $mode record with options, sizes and cycles"; exit 1; }
done
# the Pico 2's cache-on keys outside even by their fastest call are flagged in the records, not passed silently
flag=$(grep -oE ', [0-9]+ keys outside, flagged$' "$T/check.txt" | sed 's/^, //' || true)
echo "$mode check: as expected${flag:+, $flag} ($want runs)"
