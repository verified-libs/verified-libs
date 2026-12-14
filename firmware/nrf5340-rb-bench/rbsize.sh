#!/usr/bin/env bash
# rbsize.sh [BOARD...]: the ring buffers' size records (tools-v1.17, next-tools item 24): for every board (default:
# nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350) rbsize.py in the benchmark's toolchain image, one record per
# configuration, OUT/<board>/<adapter>.json (rb-size/1). Host only: no board is touched.
# Run it in a joined tree (tools-v1.17 or later and the libraries' branches, lab/tools/model/join.py): configs.txt,
# libs.lock and the Makefile's library lines exist only there. A unit's size is measured as the tools version it is
# tested on builds it (the owner, 2026-12-12): join the unit at the commit of its own measurements.
# Environment:
#   OUT        where the records go (default ../../records/rb-size)
#   ONLY       ADAPTER[,ADAPTER...]: only these configurations (default: all of configs.txt)
#   BUILT_AS   the tools tag the configurations are tested on (their records'), named in each record
#   MEASURED_BY the tools tag this step comes from, named in each record
#   COMMITS    a file of the joined commits, one "<branch> <commit>" per line (a joined tree has no .git)
#   NRF5_SDK   as onebuild.sh, for Nordic's configuration on the nRF5340
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
boards=${*:-nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350}
IMG=verified-libs/toolchain:2026-11-13   # the benchmark's image (onebuild.sh)
OUT=$(mkdir -p "${OUT:-../../records/rb-size}" && cd "${OUT:-../../records/rb-size}" && pwd)
[ -n "${BUILT_AS:-}" ] && [ -n "${MEASURED_BY:-}" ] || { echo "rbsize: BUILT_AS and MEASURED_BY are needed" >&2; exit 2; }
[ -n "${COMMITS:-}" ] && [ -s "$COMMITS" ] || { echo "rbsize: COMMITS (the joined commits) is needed" >&2; exit 2; }
commit=$(awk 'NF == 2 {printf "%s%s %s", (n++ ? ", " : ""), $1, $2}' "$COMMITS")
mkdir -p build
libs=$(bash fetch-libs.sh)
if [ -n "${NRF5_SDK:-}" ]; then bash nrf5-sdk.sh "$NRF5_SDK" >/dev/null; fi
toolchain=$(podman run --rm "$IMG" cat /etc/verified-libs/toolchain.json)
for b in $boards; do
    [ -d "../common/$b" ] || { echo "unknown board $b" >&2; exit 2; }
    only=${ONLY:-}
    if [ "$b" != nrf5340 ]; then   # Nordic's configuration: Nordic chips only (its licence)
        nordic=$(awk '!/^#/ && $2 == "nordic" {print $1}' configs.txt | paste -sd,)
        if [ -n "$only" ] && [ -n "$nordic" ]; then only=$(echo "$only" | tr ',' '\n' | grep -vxF -f <(echo "$nordic" | tr ',' '\n') | paste -sd, || true)
        elif [ -z "$only" ] && [ -n "$nordic" ]; then only=$(awk '!/^#/ && NF >= 3 && $2 != "nordic" {print $1}' configs.txt | paste -sd,); fi
        [ -n "$only" ] || { echo "$b: nothing to size"; continue; }
    fi
    mkdir -p "build/rbsize-$b" "$OUT/$b"
    jq -n --arg board "$b" --arg bench_commit "$commit" --arg img "$IMG" --argjson toolchain "$toolchain" --arg libs "$libs" \
        --arg built "$BUILT_AS" --arg by "$MEASURED_BY" --arg time "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
        '{fwboard: $board, bench_commit: $bench_commit, toolchain_image: $img, toolchain: $toolchain, opt: "-O2",
          libs_pinned: ($libs | split("\n")), built_as: $built, measured_by: $by, time: $time}' > "build/rbsize-$b/prov.json"
    podman run --rm --network=none -v "$PWD/..":/work:Z -w /work/nrf5340-rb-bench "$IMG" \
        sh -c "make clean >/dev/null && python3 -I rbsize.py --out build/rbsize-$b/out --prov build/rbsize-$b/prov.json ${only:+--only $only} -- BOARD=$b" \
        > "build/rbsize-$b/run.log" 2>&1 || { echo "$b: rbsize failed, see build/rbsize-$b/run.log" >&2; tail -n 5 "build/rbsize-$b/run.log" >&2; exit 1; }
    cp build/rbsize-$b/out/*.json "$OUT/$b/"
    echo "$b: $(ls build/rbsize-$b/out/*.json | wc -l) records in $OUT/$b"
done
