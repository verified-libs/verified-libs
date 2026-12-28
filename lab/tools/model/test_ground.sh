#!/bin/bash
# test_ground.sh RELEASE_TREE REPO LIB_BRANCH TIMERS_TREE: repeat by the ledger (lab/tools/ground.py, ground.sh), no
# VL_TREE:
#   1-7  a release tree with these tools (RELEASE_TREE, its changed tools files replaced by this checkout's): one record
#        of each series, rebuilt by its verify script on its ground (ledger, or the tools' proof for a library on an
#        older tag): MATCH; the timers and timers-isr series in TIMERS_TREE instead, a release-style tree at these
#        tools (from tools-v1.19.0: costverify and timersverify build with the tree's own build.py and Rust crate,
#        files joined from the tools' part and the libraries' lines, which the overlay of changed tools files cannot
#        bring into an older tree; the reviewer, 2026-12-14); except a series whose shared pins these tools moved (MOVED below, the owner's rule of
#        2026-12-12: a record stays valid at its own ledger tag): its old record does not build in the overlaid tree,
#        so exit 2, its ledger ground named and the printed command of its own check at the library's commit;
#   8    a public-style clone of LIB_BRANCH from REPO (one branch), these tools merged in as a roll would: one of its
#        records by its path under libs/: joined, ground "ledger", MATCH;
#   9    the release tree without the record's ledger line and proof line: it stops (exit 2, "not known to rebuild");
#   10   a tools checkout: refused (exit 2);
#   11   tools with no proof file: a library on an older tag gets its ledger ground and this tree is tried (MATCH), and
#        the command printed, the library's own check at its commit (check-lib.sh), works there.
#   14   a record at an older tools tag than its library's branch: the page's section named instead of that command;
#   12   a proof of one series only (as tools-v1.4's: the stress records): a record of another series keeps its ledger
#        ground; a record of that series without a line in it has none (ground.py check, no build).
#   13   a tools version without a proof of a series (as tools-v1.4.2 of the stress records): its record has no ground
#        until proofs/<tag>-carried.tsv carries the earlier proof, then the earlier proof's MATCH (no build).
# The release's tools may have a proof file (v1.0-v1.2) or not (v1.3 on); the expectations follow. Run from a checkout
# of tools (case 10 refuses it). The verify scripts' own environment (VL_*_LIBS_FROM, the library mirror) is passed
# through. Builds in podman.
H=$(cd "$(dirname "$0")/../../.." && pwd)
[ $# = 4 ] || { sed -n '2,17p' "$0"; exit 2; }
rel=$(cd "$1" && pwd); repo=$2; lib=$3; ttree=$(cd "$4" && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/test-ground.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
# every case's own temporary trees (the verifiers' kept builds of the "pins moved" cases, check-lib's work) go under $T
# and with it (next-tools-version note 49: some 1.5 GB a run stayed in the shared TMPDIR)
export TMPDIR=$T/tmp; mkdir -p "$TMPDIR"
tag=$(awk '$1 == "tools" {print $2}' "$rel/RELEASE")
# the release's tools with or without a proof file (tools-v1.3 on: none, a tag rests on tag.sh): the ground of a library
# on an older tag is the proof's line, or its ledger line with its own check's command
NOPROOF="ground: ledger: MATCH at [0-9a-f]+ \(tools-v[0-9.]+\); this tree's tools are TAG, which the library has not taken"
# a proof speaks only for the series it rebuilt (ground.py, 2026-12-09): "the release's tools prove series S" is a line
# of records/S/ in their proof file, not the file's being there
proves() { [ -f "$rel/lab/tools/model/proofs/$tag.tsv" ] && grep -q "^records/$1/" "$rel/lab/tools/model/proofs/$tag.tsv"; }
# files that left the tools for a library: a release has them from the library's part, so the older tree keeps its own
OWNED="kinds/crc/adapter_rust.c kinds/crc/rust/*"   # lib/crc-rs, tools-v1.21.48
owned() { local p; set -f; for p in $OWNED; do [[ $1 == $p ]] && { set +f; return 0; }; done; set +f; return 1; }
# a tree with this checkout's changed tools files laid over the ones its RELEASE names (BASE: that tools tag or commit)
overlay() {   # SRC DST BASE
    cp -a "$1" "$2" || exit 2
    for f in $(git -C "$H" diff --name-only "$3" HEAD -- . ':!*.tools' ':!libs') ; do
        if [ -f "$H/$f" ]; then mkdir -p "$(dirname "$2/$f")"; cp "$H/$f" "$2/$f"; elif ! owned "$f"; then rm -f "$2/$f"; fi
    done
}
overlay "$rel" "$T/rel" "$tag"
overlay "$ttree" "$T/new" "$(awk '$1 == "tools" {print $3}' "$ttree/RELEASE")"
ok=0; n=0
case_() {   # NAME EXPECTED_RC GREP... -- CMD...
    local name=$1 want=$2; shift 2; local pats=()
    while [ "$1" != -- ]; do pats+=("$1"); shift; done; shift
    n=$((n+1)); local out rc good=1
    out=$("$@" 2>&1); rc=$?
    [ "$rc" = "$want" ] || good=0
    for p in "${pats[@]}"; do grep -qE -- "$p" <<<"$out" || good=0; done
    if [ $good = 1 ]; then ok=$((ok+1)); echo "ok   $name"; else echo "FAIL $name (rc $rc)"; tail -n 8 <<<"$out" | sed 's/^/     /'; fi
}
# the libraries' copies a series' script may take, as prove.sh and check-lib.sh give them (no download)
from() { local f; case $1 in crc) f=${VL_CRC_LIBS_FROM:-} ;; pools|pools-isr) f=${VL_POOLS_LIBS_FROM:-} ;;
    timers|timers-isr) f=${VL_TIMERS_LIBS_FROM:-} ;; protobuf) f=${VL_PROTOBUF_LIBS_FROM:-} ;; *) f=${VL_LIBS_FROM:-} ;; esac
    [ -d "$f" ] && echo "VL_LIBS_FROM=$f VL_TIMERS_LIBS_FROM=$f VL_PROTOBUF_LIBS_FROM=$f" || echo "-u VL_LIBS_FROM"; }
unset WORK   # check-lib.sh's work directory: its own, new one
declare -A S=( [bench-v2]=firmware/nrf5340-rb-bench/oneverify.sh [crc]=kinds/crc/bench/crcverify.sh
  [pools]=kinds/pools/bench/poolverify.sh [pools-isr]=kinds/pools-isr/bench/isrverify.sh
  [timers-isr]=kinds/timers/bench/timersverify.sh [timers]=kinds/timers/bench/costverify.sh
  [protobuf]=kinds/protobuf/bench/protoverify.sh )
# the series whose shared pins moved at tools-v1.18 (embassy-sync 0.9.0 and mutex-traits in the bench's lock and the
# Rust adapters' Cargo.lock; heapless 0.9.4 in the pools' lock and the pools' Rust crate): their records stand on their
# own ledger tags and are not rebuilt with these tools; every other series must still MATCH (carrying by a byte-identical
# image is kept)
MOVED=" bench-v2 pools pools-isr "
for s in bench-v2 crc pools pools-isr timers-isr timers protobuf; do
    t=$T/rel; case $s in timers|timers-isr) t=$T/new ;; esac
    # one record of the series with a MATCH line; for protobuf one of a library on an older tag than the release's
    r=$(cat "$t"/records/ledger/libs/*/*/*.tsv | grep -v '^#' | awk -F'\t' -v s="records/$s/" -v t="$tag" -v p="$s" \
        'index($1, s) == 1 && $6 == "MATCH" && (p != "protobuf" || $5 != t) {print $1; exit}')
    [ -n "$r" ] || { n=$((n+1)); echo "FAIL $s: no record with a ledger line"; continue; }
    g="ground: ledger: MATCH at"
    if [ "$s" = protobuf ]; then proves protobuf && g="ground: proof of $tag: MATCH for this record; the library stands on" || g=${NOPROOF//TAG/$tag}; fi
    if [[ $MOVED == *" $s "* ]]; then
        case_ "$s (pins moved): $r" 2 "ground: ledger: MATCH at" "the record's own check, at the library's commit: git -C" \
            -- env -u VL_TREE $(from "$s") VL_REPO="$t" bash "$t/${S[$s]}" "$t/$r"
    else
        case_ "$s: $r" 0 "$g" ": MATCH$" -- env -u VL_TREE $(from "$s") VL_REPO="$t" bash "$t/${S[$s]}" "$t/$r"
    fi
done
# 8: a library branch's clone, these tools merged in (as roll.sh does), a record by its path under libs/
git clone -q --single-branch --branch "$lib" "$repo" "$T/lib" && git -C "$T/lib" fetch -q "$H" HEAD --tags \
  && git -C "$T/lib" -c user.name=t -c user.email=t@t merge -q --no-edit FETCH_HEAD >/dev/null
r=$(cd "$T/lib" && find libs -path '*/files/records/crc/*' -name '*.json' | sort | head -1)
case_ "library clone: $r" 0 "joined into" "ground: ledger: MATCH at" ": MATCH$" -- env -u VL_TREE -u VL_REPO $(from crc) bash -c "cd '$T/lib' && bash kinds/crc/bench/crcverify.sh '$r'"
# 11 (before 9 changes the tree): tools with no proof file (from tools-v1.3 a tag rests on static checks and tests): a
# record of a library on an older tag gets its ledger ground, this tree is tried (MATCH), and the printed command, the
# library's own check at its commit, works there (run in a clone of REPO)
r=$(cat "$T/rel"/records/ledger/libs/*/*/*.tsv | grep -v '^#' | awk -F'\t' -v t="$tag" 'index($1, "records/protobuf/") == 1 && $6 == "MATCH" && $5 != t {print $1; exit}')
t11=$tag; proves protobuf && { t11=tools-v0.0-test; sed -i "s/^tools [^ ]* /tools $t11 /" "$T/rel/RELEASE"; }
case_ "no proof file: $r" 0 "${NOPROOF//TAG/$t11}" ": MATCH$" \
    -- env -u VL_TREE $(from protobuf) VL_REPO="$T/rel" bash "$T/rel/kinds/protobuf/bench/protoverify.sh" "$T/rel/$r"
cmd=$(cd "$T/rel" && python3 -I lab/tools/ground.py check . "$r" | grep -o 'git -C .*')
git clone -q --no-checkout "$repo" "$T/repo" && mkdir -p "$T/work"
cmd=${cmd//<a clone of the repository>/$T/repo}
case_ "the printed command at the library's commit" 0 "MATCH" -- env -u VL_TREE -u VL_REPO bash -c "cd '$T/work' && $cmd"
sed -i "s/^tools $t11 /tools $tag /" "$T/rel/RELEASE"
# 12: a partial proof (2026-12-09: tools-v1.4's proof rebuilt the stress records only, and ground.py read it as speaking
# for every record): the proof of the release's tools, for this case, one line of another series
pf="$T/rel/lab/tools/model/proofs/$tag.tsv"; [ -f "$pf" ] && cp "$pf" "$T/proof.keep"
mkdir -p "$(dirname "$pf")"; printf '# a partial proof\nrecords/stress/x/board-rb-stress-single-20990101T000000Z.json\tMATCH\tx\t-\n' > "$pf"
r=$(cat "$T/rel"/records/ledger/libs/*/*/*.tsv | grep -v '^#' | awk -F'\t' 'index($1, "records/crc/") == 1 && $6 == "MATCH" {print $1; exit}')
case_ "partial proof, another series: $r" 0 "^ground	" -- bash -c "cd '$T/rel' && python3 -I lab/tools/ground.py check . '$r'"
mkdir -p "$T/rel/records/stress/x" && printf '{}\n' > "$T/rel/records/stress/x/board-rb-stress-single-20990101T000001Z.json"
case_ "partial proof, its own series without a line" 0 "^none	.*not known to rebuild" \
    -- bash -c "cd '$T/rel' && python3 -I lab/tools/ground.py check . records/stress/x/board-rb-stress-single-20990101T000001Z.json"
rm -rf "$T/rel/records/stress/x"; rm -f "$pf"; [ -f "$T/proof.keep" ] && cp "$T/proof.keep" "$pf"
# 13: a later tools tag with no proof file; the release's proof carried to it by a line of <tag>-carried.tsv
pf="$T/rel/lab/tools/model/proofs/$tag.tsv"
r=$( [ -f "$pf" ] && awk -F'\t' '!/^#/ && $1 ~ /^records\/[^\/]+\// && $2 == "MATCH" {print $1; exit}' "$pf")
if [ -n "$r" ]; then
    s=$(cut -d/ -f2 <<<"$r"); t9=tools-v9.9.9
    sed -i "s/^tools $tag /tools $t9 /" "$T/rel/RELEASE"
    case_ "no proof of the series at $t9: $r" 0 "^none	" -- bash -c "cd '$T/rel' && python3 -I lab/tools/ground.py check . '$r'"
    printf '# test\n%s\t%s\tno build input of the series changed (test)\n' "$s" "$tag" > "$T/rel/lab/tools/model/proofs/$t9-carried.tsv"
    case_ "carried from $tag: $r" 0 "^ground	.*proof of $tag: MATCH for this record; carried to $t9" \
        -- bash -c "cd '$T/rel' && python3 -I lab/tools/ground.py check . '$r'"
    rm -f "$T/rel/lab/tools/model/proofs/$t9-carried.tsv"; sed -i "s/^tools $t9 /tools $tag /" "$T/rel/RELEASE"
else
    n=$((n+2)); ok=$((ok+2)); echo "ok   carried (no proved series in $tag's proof: nothing to carry)"
fi
# 14 (tools-v1.21.37): a record whose last MATCH is at an older tools tag than its library's branch stands on: no command of
# the library's check (it would leave the record at its tag), but the page's section that says how to rebuild it
r=$(cat "$T/rel"/records/ledger/libs/*/*/*.tsv | grep -v '^#' | awk -F'\t' -v t="$tag" 'index($1, "records/protobuf/") == 1 && $6 == "MATCH" && $5 != t {print $1; exit}')
l=$(basename "$(dirname "$(dirname "$(grep -rl -F "$r" "$T/rel/records/ledger/libs" | head -1)")")"); cp "$T/rel/RELEASE" "$T/RELEASE.keep"
sed -i -E "s/^tools [^ ]* /tools tools-v0.0-test /; s/^(lib $l [^ ]+) .*/\1 tools-v9.9.8/" "$T/rel/RELEASE"
case_ "an older tools tag than its library's: $r" 0 "Records that do not rebuild from a release tree" \
    -- bash -c "cd '$T/rel' && python3 -I lab/tools/ground.py check . '$r' | grep -v check-lib.sh"
cp "$T/RELEASE.keep" "$T/rel/RELEASE"
# 9: no ledger line and no proof line
r=records/crc/stm32g474/$(basename "$(ls "$T/rel"/records/crc/stm32g474/*.json | head -1)")
grep -rl -F "$r" "$T/rel/records/ledger/libs" | xargs sed -i "\\#^$r	#d"
! proves crc || sed -i "\\#^$r	#d" "$T/rel/lab/tools/model/proofs/$tag.tsv"
case_ "no ground: $r" 2 "not known to rebuild" -- env -u VL_TREE VL_REPO="$T/rel" bash "$T/rel/kinds/crc/bench/crcverify.sh" "$T/rel/$r"
# 10: a tools checkout is refused
case_ "tools checkout refused" 2 "a tools checkout" -- env -u VL_TREE VL_REPO="$H" bash "$H/kinds/crc/bench/crcverify.sh" "$H/LAYOUT.md"
echo "test_ground: $ok of $n"; [ $ok = $n ]
