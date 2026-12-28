#!/bin/bash
# listing.sh DIR: a library branch's records under DIR (its part: DIR/libs/...), by their series, one per line:
# "<series>\t<group>\t<record>" (check-lib.sh). A verify script names a record by its last two path parts, so the records
# of a deeper directory go in a call of their own (the group). A unit's files/records/<series>/...: its tree path; a
# configuration's configs/<id>/records/<dir>/<file>.json: its path under libs/. A configuration's copies of the shared
# records (lab/tools/model/shared_copies.py): timers-sizes/ the timers series (costverify.sh), crc-sizes/ their own
# (crcsizecheck.sh), size-extract-<date>/ and campaign-<date>/ "copies" (no image checksum: listed, not checked).
# A dated record of the four kinds (tools-v1.21.23 and .24: <series>-<date>/): its series by the name without the date;
# timers-sizes-<date>/ the timers series, pools-isr-b301-<date>/ pools-isr (tools-v1.21.26).
# The special directories' series come from the kinds' descriptors (series_dir: a regular expression of the directory,
# its series, a pattern a file must match or it is not listed; kinds.py registry dirs; tools-v1.21.28), then a dated
# record's series is its directory without the date, else "unknown:<dir>".
rules=$(python3 -I -B "$(dirname "$0")/kinds.py" registry dirs) || exit 2
cd "$1" || exit 2
{
    find libs -path '*/files/records/*' -name '*.json' | sed -E 's#^libs/[^/]+/(common|[^/]+/[^/]+)/files/##' \
        | awk -F/ '{g = $0; sub(/\/[^\/]*\/[^\/]*$/, "", g); print $2 "\t" g "\t" $0}'
    find libs -path '*/configs/*/records/*/*.json' ! -name '*.cov.json' ! -name options.json ! -name summary.json \
        | awk -F/ -v rules="$rules" 'BEGIN { n = split(rules, L, "\n"); for (i = 1; i <= n; i++) { split(L[i], x, "\t"); re[i] = x[1]; se[i] = x[2]; fl[i] = x[3] } }
            {d = $(NF - 1); f = $NF; s = ""
            for (i = 1; i <= n; i++) if (re[i] != "" && d ~ re[i]) { if (fl[i] != "" && f !~ fl[i]) next; s = se[i]; break }
            if (s != "") ;
            else if (d ~ /-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/) { s = d; sub(/-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/, "", s) }
            else s = "unknown:" d
            g = $0; sub(/\/[^\/]*\/[^\/]*$/, "", g); print s "\t" g "\t" $0}'
} | sort -t$'\t' -k3
