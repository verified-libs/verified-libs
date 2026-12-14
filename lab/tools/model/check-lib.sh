#!/bin/bash
# check-lib.sh REPO BRANCH [BRANCH...]: check a library branch alone (LAYOUT.md, gate 3).
#   A clean clone of REPO's BRANCH only (with the other BRANCHes it needs, e.g. a held helper, fetched beside it); its
#   tree put together (join.py: the tools in the branch, its libs/ and theirs); each of BRANCH's records rebuilt from
#   that tree (VL_TREE=1) by its series' verify script and compared as that script does; then readinv.py on those
#   builds (no image reads another library's file: a cross read or an unplaced read fails the check).
#   BRANCH's records (the reviewer's ruling of 2026-12-14: every record under a branch stands on the tools and that
#   branch alone): those under a unit's files/records/ (their tree paths), and those under a configuration,
#   configs/<id>/records/<dir>/: a dated record of a series (<series>-<YYYY-MM-DD>/<board>.json, e.g. option B's
#   riders), a size record (rb-size*/: no image checksum) and a campaign's records (overnight-*/, mp-campaign-*/:
#   *-stress-*.json, the configuration's own copy, firmware/common/member_record.py, rebuilt image by image at their
#   recorded addresses by verify-build.sh). A configuration's record is named by its path under libs/ in results.tsv
#   and the ledger. The stress builds are not kept (no read inventory: built without -MD; readinv.py says so).
# Output, in WORK (default a new directory under ${TMPDIR:-/tmp}): verify-*.log, results.tsv (record, MATCH|DIFFERS|
#   stays|not checked, the verify line), and one summary line on stdout. Exit 0 when every record with an image
#   checksum is MATCH or stays at the tag of its earlier MATCH line (stays.py; the owner's rule of 2026-12-12), 1 when
#   one is neither, 2 when the check could not run.
# Environment: WORK; VL_LIB_MIRROR (a library mirror, lab/tools/lib-mirror.py); the kinds' VL_*_LIBS_FROM as the
#   verify scripts read them; NRF5_SDK for the nRF5340's Nordic configurations.
# The series -> verify script table is the tools' own (no library is named here).
set -u
[ $# -ge 2 ] || { sed -n '2,11p' "$0" >&2; exit 2; }
repo=$1; br=$2; shift 2
HERE=$(cd "$(dirname "$0")" && pwd)
W=${WORK:-$(mktemp -d "${TMPDIR:-/tmp}/check-lib.XXXXXX")} || exit 2
mkdir -p "$W"; t0=$SECONDS
git clone -q --single-branch -b "$br" "$repo" "$W/clone" || { echo "check $br: clone failed"; exit 2; }
for x in "$@"; do git -C "$W/clone" fetch -q "$repo" "$x:refs/remotes/join/$x" || { echo "check $br: fetch of $x failed"; exit 2; }; done
c=$(git -C "$W/clone" rev-parse --short=12 HEAD)
d=$(git -C "$W/clone" describe --tags --match 'tools-v*' HEAD 2>/dev/null || echo "no tools tag")
mkdir -p "$W/parts/branch" "$W/parts/tools"
git -C "$W/clone" archive HEAD | tar -x -C "$W/parts/branch" || exit 2
# the branch holds the tools and its own libs/: tools part apart, libs part apart, so that join.py sees each once
(cd "$W/parts/branch" && tar -c --exclude=./libs . ) | tar -x -C "$W/parts/tools"
rm -rf "$W/parts/tools/libs"; find "$W/parts/branch" -mindepth 1 -maxdepth 1 ! -name libs -exec rm -rf {} +
dirs=("$W/parts/tools" "$W/parts/branch")
for x in "$@"; do mkdir -p "$W/parts/x-${x//\//_}"; git -C "$W/clone" archive "join/$x" libs | tar -x -C "$W/parts/x-${x//\//_}"; dirs+=("$W/parts/x-${x//\//_}"); done
python3 -I -B "$W/parts/tools/lab/tools/model/join.py" "$W/tree" "${dirs[@]}" > "$W/join.log" || { echo "check $br: join failed: $(tail -1 "$W/join.log")"; exit 2; }
# this branch's records, by their series: "<series>\t<group>\t<record>" (a verify script names a record by its last two
# parts: records of a deeper directory go in a call of their own). A unit's files/records/<series>/...: its tree path;
# a configuration's configs/<id>/records/<dir>/<file>.json: its path under libs/ (the file is read from the branch part)
listing=$(cd "$W/parts/branch" && {
    find libs -path '*/files/records/*' -name '*.json' | sed -E 's#^libs/[^/]+/(common|[^/]+/[^/]+)/files/##' \
        | awk -F/ '{g = $0; sub(/\/[^\/]*\/[^\/]*$/, "", g); print $2 "\t" g "\t" $0}'
    find libs -path '*/configs/*/records/*/*.json' ! -name '*.cov.json' ! -name options.json ! -name summary.json \
        | awk -F/ '{d = $(NF - 1); f = $NF
            if (d ~ /^(overnight|mp-campaign)-/) { if (f !~ /-stress-/) next; s = "stress-campaigns" }
            else if (d ~ /^rb-size/) s = "rb-size"
            else if (d ~ /-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/) { s = d; sub(/-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/, "", s) }
            else s = "unknown:" d
            g = $0; sub(/\/[^\/]*\/[^\/]*$/, "", g); print s "\t" g "\t" $0}'
    } | sort -t$'\t' -k3)
recs=$(cut -f3 <<<"$listing")
[ -n "$listing" ] || recs=""
n=$(wc -w <<<"$recs")
echo "check $br: at $c ($d), $n records, put together in $((SECONDS - t0)) s" > "$W/summary.txt"
grep 'duplicate, identical' "$W/join.log" | sed "s|^join:|check $br:|" >> "$W/summary.txt"
cd "$W/tree" || exit 2
declare -A script=( [bench-v2]=firmware/nrf5340-rb-bench/oneverify.sh [crc]=kinds/crc/bench/crcverify.sh
  [pools]=kinds/pools/bench/poolverify.sh [pools-isr]=kinds/pools-isr/bench/isrverify.sh
  [timers-isr]=kinds/timers/bench/timersverify.sh [timers]=kinds/timers/bench/costverify.sh
  [protobuf]=kinds/protobuf/bench/protoverify.sh
  [stress]=lab/tools/verify-build.sh [stress-campaigns]=lab/tools/verify-build.sh )
: > "$W/results.tsv"; worst=0
# the file a record is read from: a tree path in this tree, a configuration's record in the branch part
src_of() { case $1 in libs/*) echo "$W/parts/branch/$1" ;; *) echo "$1" ;; esac; }
for sg in $(cut -f1,2 <<<"$listing" | sort -u | tr '\t' '|'); do
    series=${sg%%|*}; g=${sg#*|}
    mine=$(awk -F'\t' -v s="$series" -v g="$g" '$1 == s && $2 == g {print $3}' <<<"$listing")
    s=${script[$series]:-}
    for r in $mine; do
        python3 -I -c "import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if any(k in d for k in ('image_sha256','images_sha256','images','rows')) else 1)" "$(src_of "$r")" \
            || { printf '%s\tnot checked\tno image checksum\n' "$r" >> "$W/results.tsv"; }
    done
    mine=$(for r in $mine; do grep -q "^$r	" "$W/results.tsv" || echo "$r"; done)
    [ -n "$mine" ] || continue
    [ -n "$s" ] || { for r in $mine; do printf '%s\tnot checked\tno verify script for the series %s\n' "$r" "$series" >> "$W/results.tsv"; done; worst=1; continue; }
    log="$W/verify-${series}-${g//\//_}.log"
    # the libraries' copies a series' script may take (as lab/tools/image-ledger.py gave them), when there
    case $series in
        crc) from=${VL_CRC_LIBS_FROM:-$HOME/vl-next/kind-crc} ;;
        pools|pools-isr) from=${VL_POOLS_LIBS_FROM:-$HOME/vl-next/kind-pools} ;;
        timers|timers-isr) from=${VL_TIMERS_LIBS_FROM:-$HOME/vl-scratch/kind-timers-libs} ;;
        protobuf) from=${VL_PROTOBUF_LIBS_FROM:-$HOME/vl-scratch/kind-protobuf-libs} ;;
        *) from=${VL_LIBS_FROM:-} ;;
    esac
    [ -d "$from" ] || from=""
    keep=1; case $series in stress|stress-campaigns) keep=0 ;; esac   # no read inventory for the stress tests
    # VL_UNITS: the parts' libs/<lib>/<kind>/<unit>/unit.tsv, for the configurations' own pins (lab/tools/ownpins.py)
    VL_UNITS="$W/parts" VL_KEEP=$keep VL_LIBS_FROM=$from VL_TIMERS_LIBS_FROM=$from VL_PROTOBUF_LIBS_FROM=$from VL_TREE=1 VL_REPO="$W/tree" bash "$s" $(for r in $mine; do src_of "$r"; done) > "$log" 2>&1
    for r in $mine; do
        name="$(basename "$(dirname "$r")")/$(basename "$r" .json)"
        line=$(python3 -I -B "$W/parts/tools/lab/tools/model/verifyline.py" "$log" "$r" || true)   # "<dir>/<name>: " or the bare "<name>: "
        case $line in
            *": MATCH"*) printf '%s\tMATCH\t%s\n' "$r" "$line" >> "$W/results.tsv" ;;
            *": DIFFERS"*)
                # the owner's rule (2026-12-12): a record stays valid at the tools version it names; one with an
                # earlier MATCH line stays at that tag (no new ledger line); one with no MATCH line anywhere fails
                at=$(python3 -I -B "$W/parts/tools/lab/tools/model/stays.py" "$W/parts" "$r")
                if [ -n "$at" ]; then printf '%s\tstays\tstays at %s; %s\n' "$r" "$at" "$line" >> "$W/results.tsv"
                else printf '%s\tDIFFERS\t%s\n' "$r" "$line" >> "$W/results.tsv"; worst=1; fi ;;
            *) printf '%s\tnot checked\t%s\n' "$r" "$(grep -m1 "$name" "$log" || tail -n 1 "$log")" >> "$W/results.tsv"; worst=1 ;;
        esac
    done
done
# ownership by reads on this check's own builds (the owner, 2026-12-07: a library's roll is the test of the tools for
# it): no image of the branch reads another library's file; a cross read or a read no part owns fails the check
own=("tools=$W/parts/tools" "$br=$W/parts/branch"); for x in "$@"; do own+=("$x=$W/parts/x-${x//\//_}"); done
kept=$(grep -h -o -E '(kept: |build kept in )\S+' "$W"/verify-*.log 2>/dev/null | awk '{print $NF}' | sort -u)
if [ -n "$kept" ]; then
    python3 -I -B "$W/parts/tools/lab/tools/model/readinv.py" $kept -- "${own[@]}" > "$W/readinv.txt" 2>&1 || worst=1
    [ "${CHECK_KEEP:-0}" = 1 ] || for k in $kept; do rm -rf "${k:?}"; done
else
    echo "readinv: no build kept" > "$W/readinv.txt"
fi
m=$(grep -c $'\tMATCH\t' "$W/results.tsv"); k=$(grep -c $'\tnot checked\tno image checksum' "$W/results.tsv")
st=$(grep -c $'\tstays\t' "$W/results.tsv")
echo "check $br: $m of $((n - k)) MATCH, $st stay at their earlier tag ($k without an image checksum); $(tail -n 1 "$W/readinv.txt"); wall $((SECONDS - t0)) s (work $W)" >> "$W/summary.txt"
cat "$W/summary.txt"
exit $worst
