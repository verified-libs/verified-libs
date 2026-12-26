#!/usr/bin/env bash
# crcsizes.sh [OUT]: the CRC kind's sizes records (tools-v1.13): the cross builds of step 4 (cross.sh, `make cross`: every
# configuration for the four cores at -Os and -O2, and the board's CRC unit for each board of boards.txt) in the
# toolchain image of the benchmark, then sizes.py --records: one record per core, OUT/<core>.json (default
# records/crc/sizes), with what built them. Host only: no board is touched.
# Run it in a joined tree (tools and the CRC libraries' branches, lab/tools/model/join.py): libs.lock, configs.txt and the
# Makefile's library lines exist only there. Environment: LIBS (default ~/vl-next/kind-crc, fetched by ../fetch.sh from
# ../libs.lock); COMMITS: a file of the joined commits, one "<branch> <commit>" per line (the join's argument file), which
# the records name as what built them (a joined tree has no .git). KB_ADAPTERS (a comma list, the library's adapters;
# kind-boards.sh's shared_build sets it with MC, the measuring commit; tools-v1.21.24): one record per configuration and
# core from the start instead, OUT/<core>/<adapter>.json (sizes.py --per-config), its bench_commit the measuring commit
# (the commit of the board records it goes with).
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
OUT=$(mkdir -p "${1:-../../../records/crc/sizes}" && cd "${1:-../../../records/crc/sizes}" && pwd)
IMG=verified-libs/toolchain:2026-11-13
LIBS=${LIBS:-$HOME/vl-next/kind-crc}
libs=$(LIBS="$LIBS" bash ../fetch.sh)
toolchain=$(podman run --rm "$IMG" cat /etc/verified-libs/toolchain.json)
[ -n "${COMMITS:-}" ] && [ -s "$COMMITS" ] || { echo "crcsizes: COMMITS (the joined commits) is needed" >&2; exit 2; }
commit=$(awk 'NF == 2 {printf "%s%s %s", (n++ ? ", " : ""), $1, $2}' "$COMMITS")
PER=()
if [ -n "${KB_ADAPTERS:-}" ]; then
    [ -n "${MC:-}" ] || { echo "crcsizes: KB_ADAPTERS needs MC (the measuring commit)" >&2; exit 2; }
    commit=${MC:0:12}; PER=(--per-config "$KB_ADAPTERS")
fi
rm -rf "${PWD:?}/../build/x"; mkdir -p ../build
podman run --rm --network=none -v "$PWD/../../..":/work:Z -v "$LIBS":/libs:ro,Z -w /work/kinds/crc "$IMG" \
    sh -c "make --no-print-directory LIBS=/libs gen >/dev/null && make --no-print-directory LIBS=/libs cross" > ../build/cross.log 2>&1 \
    || { echo "crcsizes: the cross builds failed, see kinds/crc/build/cross.log" >&2; tail -n 5 ../build/cross.log >&2; exit 1; }
jq -n --arg bench_commit "$commit" --arg img "$IMG" --argjson toolchain "$toolchain" --arg libs "$libs" \
    --arg time "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    '{bench_commit: $bench_commit, toolchain_image: $img, toolchain: $toolchain, libs_pinned: ($libs | split("\n")),
      time: $time}' > ../build/x/prov.json
podman run --rm --network=none -v "$PWD/../../..":/work:Z -v "$OUT":/out:Z -w /work/kinds/crc "$IMG" \
    python3 -I sizes.py build/x --records /out build/x/prov.json "${PER[@]}"
echo "crcsizes: $(find "$OUT" -name '*.json' | wc -l) records in $OUT"
