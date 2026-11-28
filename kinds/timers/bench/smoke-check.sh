#!/bin/bash
# The check after a smoke job of the timers concurrency series (lab/plans/2026-11-28-timers-step2-boards.md,
# section 4), as kinds/pools-isr/smoke-check.sh: records made from the smoke's run directory, outside the
# repository, with records.py: one per image of the smoke (default 5: the two controls caught, the reference with
# interrupts off passing, one C and one Rust configuration), each of mode "smoke", with option registers and some
# coverage. Run in the series worktree, in the toolchain image for objdump:
#   bash kinds/timers/bench/smoke-check.sh RUNDIR [COUNT]
# Exit 0: as expected. The records it makes are deleted at the end.
set -euo pipefail
cd "$(dirname "$0")/.."
D=$(cd "${1:?run directory}" && pwd)
want=${2:-5}
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-timers-smoke.XXXXXX")
trap 'rm -rf "${T:?}"' EXIT
podman run --rm -v "$PWD/../..":/work:Z -v "$D":/run:ro,Z -v "$T":/out:Z -w /work/kinds/timers \
    verified-libs/toolchain:2026-11-13 python3 -I bench/records.py --out /out /run | tee "$T/check.txt"
n=$(find "$T" -name 'adapter_*.json' | wc -l)
grep -q "^$want records, 0 problems" "$T/check.txt" && [ "$n" = "$want" ] \
    || { echo "FAIL: not $want records without a problem"; exit 1; }
for f in $(find "$T" -name 'adapter_*.json'); do
    jq -e '.mode == "smoke" and .coverage.reached > 0 and (.option_registers | length) > 0' "$f" >/dev/null \
        || { echo "FAIL: $f: not a smoke record, or no coverage or no options"; exit 1; }
done
echo "smoke check: as expected"
