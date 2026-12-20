#!/bin/bash
# listing.sh DIR: a library branch's records under DIR (its part: DIR/libs/...), by their series, one per line:
# "<series>\t<group>\t<record>" (check-lib.sh). A verify script names a record by its last two path parts, so the records
# of a deeper directory go in a call of their own (the group). A unit's files/records/<series>/...: its tree path; a
# configuration's configs/<id>/records/<dir>/<file>.json: its path under libs/. A configuration's copies of the shared
# records (lab/tools/model/shared_copies.py): timers-sizes/ the timers series (costverify.sh), crc-sizes/ their own
# (crcsizecheck.sh), size-extract-<date>/ and campaign-<date>/ "copies" (no image checksum: listed, not checked).
# A dated record of the four kinds (tools-v1.21.23 and .24: <series>-<date>/): its series by the name without the date;
# timers-sizes-<date>/ the timers series, pools-isr-b301-<date>/ pools-isr (tools-v1.21.26).
cd "$1" || exit 2
{
    find libs -path '*/files/records/*' -name '*.json' | sed -E 's#^libs/[^/]+/(common|[^/]+/[^/]+)/files/##' \
        | awk -F/ '{g = $0; sub(/\/[^\/]*\/[^\/]*$/, "", g); print $2 "\t" g "\t" $0}'
    find libs -path '*/configs/*/records/*/*.json' ! -name '*.cov.json' ! -name options.json ! -name summary.json \
        | awk -F/ '{d = $(NF - 1); f = $NF
            if (d ~ /^(overnight|mp-campaign)-/) { if (f !~ /-stress-/) next; s = "stress-campaigns" }
            else if (d ~ /^rb-size/) s = "rb-size"
            else if (d == "timers-sizes" || d ~ /^timers-sizes-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/) s = "timers"
            else if (d ~ /^pools-isr-b301-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/) s = "pools-isr"
            else if (d == "crc-sizes") s = "crc-sizes"
            else if (d ~ /^(size-extract|campaign)-[0-9]+$/) s = "copies"
            else if (d ~ /-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/) { s = d; sub(/-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/, "", s) }
            else s = "unknown:" d
            g = $0; sub(/\/[^\/]*\/[^\/]*$/, "", g); print s "\t" g "\t" $0}'
} | sort -t$'\t' -k3
