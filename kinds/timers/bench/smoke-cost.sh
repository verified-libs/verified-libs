#!/bin/bash
# The check after a smoke job of the timers cost series (lab/plans/2026-11-28-timers-cost.md, section 5), as
# smoke-check.sh for the concurrency series: records made from the smoke's run directory, outside the repository,
# with costrecords.py: first the board's sizes record from the build the job ran (build/c1/<board>, in this
# worktree), then one record per configuration of the smoke, each of mode "smoke", with option registers, every
# image's sha256 the one of the sizes record, and its sizes copied in.
#   bash kinds/timers/bench/smoke-cost.sh RUNDIR COUNT       (COUNT: the configurations the smoke ran)
# Exit 0: as expected. The records it makes are deleted at the end.
set -euo pipefail
cd "$(dirname "$0")/.."
D=$(cd "${1:?run directory}" && pwd)
want=${2:?the number of configurations the smoke ran}
board=$(jq -r .board "$D/build.json")
T=$(mktemp -d "$HOME/vl-scratch/vl-timers-cost-smoke.XXXXXX")
trap 'rm -rf "${T:?}"' EXIT
[ "$(jq -r .bench_commit "$D/build.json")" = "$(jq -r .bench_commit "build/c1/$board/build.json")" ] \
    || { echo "FAIL: the run directory is not of the build in build/c1/$board"; exit 1; }
python3 -I bench/costrecords.py sizes --out "$T/sizes" "build/c1/$board"
python3 -I bench/costrecords.py --smoke --sizes "$T/sizes" --out "$T/rec" "$D" | tee "$T/check.txt"
n=$(find "$T/rec" -name 'adapter_*.json' 2>/dev/null | wc -l)
grep -q "^$want records of a smoke, 0 configurations left out, 0 other problems" "$T/check.txt" && [ "$n" = "$want" ] \
    || { echo "FAIL: not $want smoke records without a problem"; exit 1; }
for f in $(find "$T/rec" -name 'adapter_*.json'); do
    jq -e '.mode == "smoke" and .schema == "timers-bench/1" and (.option_registers | length) > 0
           and .sizes.flash_bytes > 0 and ([.images[].runs[].errors] | add) == 0
           and ([.images[].runs[] | .results | length] | min) > 0' "$f" >/dev/null \
        || { echo "FAIL: $f: not a smoke record with options, sizes and results"; exit 1; }
done
echo "smoke check: as expected ($want records)"
