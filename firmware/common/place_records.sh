#!/bin/bash
# place_records.sh OUTDIR RECORDS_TO CONFIG_DIR...: a finished campaign's records under each of its configurations
# (tools-v1.6; overnight.sh and ../rb-mp-stress/campaign.sh with CONFIGS): OUTDIR's records, runs.tsv (the record column
# as the file's name, the record beside it), options.json, libs.txt, report.md and coverage.txt are copied to
# <RECORDS_TO>/libs/<lib>/<kind>/<unit>/configs/<id>/records/<campaign>/ for each CONFIG_DIR (a directory
# .../libs/<lib>/<kind>/<unit>/configs/<id> of the tree the campaign ran from); "{lib}" in RECORDS_TO stands for <lib>.
# The tools the campaign ran with (the tree's RELEASE or TOOLS line) go into tools.txt beside them.
set -euo pipefail
[ $# -ge 3 ] || { sed -n '2,7p' "$0" >&2; exit 2; }
out=$1 to=$2; shift 2
camp=$(basename "$out")
tree=$(cd "$(dirname "$0")/../.." && pwd)
# each file read on its own: an awk given a missing RELEASE stops there (mawk), and a measuring tree may have only TOOLS
tools=$(for f in "$tree/RELEASE" "$tree/TOOLS"; do [ -f "$f" ] && awk '$1 == "tools" {print $2; exit}' "$f"; done | head -n 1 || true)
for d in "$@"; do
    rel=libs/${d#*/libs/}
    lib=$(cut -d/ -f2 <<<"$rel")
    dst=${to//\{lib\}/$lib}/$rel/records/$camp
    mkdir -p "$dst"
    for f in "$out"/*.json; do
        case $(basename "$f") in summary.json) ;; *) cp "$f" "$dst/" ;; esac
    done
    for f in options.json libs.txt report.md coverage.txt; do [ -f "$out/$f" ] && cp "$out/$f" "$dst/"; done
    awk -F'\t' -v OFS='\t' 'NR == 1 {for (i = 1; i <= NF; i++) if ($i == "record") k = i} NR > 1 && k && $k != "-" {n = split($k, p, "/"); $k = p[n]} {print}' \
        "$out/runs.tsv" > "$dst/runs.tsv"
    echo "${tools:-unknown}" > "$dst/tools.txt"
    echo "records: $dst"
done
