#!/bin/bash
# place_records.sh OUTDIR RECORDS_TO CONFIG_DIR...: a finished campaign's records under each of its configurations
# (tools-v1.6; overnight.sh and ../rb-mp-stress/campaign.sh with CONFIGS): for each CONFIG_DIR (a directory
# .../libs/<lib>/<kind>/<unit>/configs/<id> of the tree the campaign ran from), that configuration's own copy of the
# campaign (member_record.py: its records cut to its own results, the control's and its own image entries; runs.tsv,
# options.json, libs.txt, report.md, coverage.txt as that tool writes them) goes to
# <RECORDS_TO>/libs/<lib>/<kind>/<unit>/configs/<id>/records/<campaign>/ (which must not exist); "{lib}" in RECORDS_TO
# stands for <lib>. The tools the campaign ran with (the tree's RELEASE or TOOLS line) go into tools.txt beside them.
set -euo pipefail
[ $# -ge 3 ] || { sed -n '2,7p' "$0" >&2; exit 2; }
out=$1 to=$2; shift 2
camp=$(basename "$out")
tree=$(cd "$(dirname "$0")/../.." && pwd)
# each file read on its own: an awk given a missing RELEASE stops there (mawk), and a measuring tree may have only TOOLS
tools=$(for f in "$tree/RELEASE" "$tree/TOOLS"; do [ -f "$f" ] && awk '$1 == "tools" {print $2; exit}' "$f"; done | head -n 1 || true)
case $camp in overnight-*) test=isr ;; mp-campaign-*) test=mp ;; *) echo "place_records: $camp: neither overnight-* nor mp-campaign-*" >&2; exit 2 ;; esac
for d in "$@"; do
    rel=libs/${d#*/libs/}
    lib=$(cut -d/ -f2 <<<"$rel")
    dst=${to//\{lib\}/$lib}/$rel/records/$camp
    mkdir -p "$(dirname "$dst")"
    # the configuration's own copy (member_record.py, the reviewer's ruling of 2026-12-14): its results, the control's
    # and its own image entries, never another library's, as the tools and its own library rebuild and check them
    python3 -I "$(dirname "$0")/member_record.py" "$test" "$tree" "$(basename "$d")" "$out" "$dst"
    echo "${tools:-unknown}" > "$dst/tools.txt"
    echo "records: $dst"
done
