#!/bin/bash
# prove.sh REPO TOOLS_REF TAG PREV_PROOF PUSHABLE PRIVATE_OUT SERIES...: the proof of a tools version (LAYOUT.md): the joined tree of TOOLS_REF
# and every library, held and helper branch's last commit in REPO (their libs/ only), each record of the SERIES given
# (records/<series>, e.g. pools-isr timers-isr timers) rebuilt from it by its verify script (VL_TREE=1); the lines go
# to lab/tools/model/proofs/TAG.tsv of the current directory (a worktree of tools), each with PREV_PROOF's line for the
# record. Ownership is proven with it (LAYOUT.md): linescan.py on the parts (no line of one owner names another's file,
# pin or generated code) and readinv.py on the kept builds (no image reads another library's file); the proof fails when
# either finds one; and refscan.py on every tools script (no script names a file that no released branch holds,
# unless it is on the reviewed list lab/tools/model/refscan-allow.tsv); and hostside.py: every host-side file
# (host-side.txt) changed since the previous tag has a reviewed row in proofs/TAG-host-side.tsv, else exit 1. A record of a branch that the list PUSHABLE (lab: lab/model/pushable.txt, one branch per line) does not name
# goes to PRIVATE_OUT instead (lab), so that a public proof names no held unit. Exit 0 when every record is MATCH. Run on
# demand (LAYOUT.md, the owner, 2026-12-07 evening): a tag rests on tag.sh, not on this rebuild.
# Environment: WORK (default a new directory under ${TMPDIR:-/tmp}), VL_LIB_MIRROR and the verify scripts' own.
set -u
export LC_ALL=C   # sort and comm in one byte order (the lists of paths below)
[ $# -ge 7 ] || { sed -n '2,11p' "$0" >&2; exit 2; }
repo=$1; ref=$2; tag=$3; prev=$4; pushable=$5; private=$6; shift 6
W=${WORK:-$(mktemp -d "${TMPDIR:-/tmp}/prove.XXXXXX")} || exit 2
mkdir -p "$W/parts/tools"; t0=$SECONDS
git -C "$repo" archive "$ref" | tar -x -C "$W/parts/tools" || exit 2
dirs=("$W/parts/tools"); libs=""; owners=("tools=$W/parts/tools")
for b in $(git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/lib refs/heads/held+*); do
    d="$W/parts/${b//\//_}"; mkdir -p "$d"; git -C "$repo" archive "$b" libs | tar -x -C "$d"; dirs+=("$d"); owners+=("$b=$d")
    grep -qx "$b" "$pushable" || (cd "$d" && find libs -path '*/files/records/*' -name '*.json' | sed -E 's#^libs/[^/]+/(common|[^/]+/[^/]+)/files/##') >> "$W/private-records.txt"
    libs="$libs $b@$(git -C "$repo" rev-parse --short=12 "$b")"
done
# the archives too, as release.sh joins them (each gives the paths its ARCHIVE-OWNS lists, less those the tools took
# over): their records are in the tree, e.g. the stress records the tools rebuild since tools-v1.4
for a in $(git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/archive); do
    grep -qx "$a" "$pushable" || continue
    d="$W/parts/${a//\//_}"; mkdir -p "$d"; git -C "$repo" archive "refs/heads/$a" | tar -x -C "$d"; dirs+=("$d")
done
python3 -I -B "$W/parts/tools/lab/tools/model/join.py" "$W/tree" "${dirs[@]}" > "$W/join.log" || { echo "prove: join failed"; exit 2; }
declare -A script=( [bench-v2]=firmware/nrf5340-rb-bench/oneverify.sh [crc]=kinds/crc/bench/crcverify.sh
  [pools]=kinds/pools/bench/poolverify.sh [pools-isr]=kinds/pools-isr/bench/isrverify.sh
  [timers-isr]=kinds/timers/bench/timersverify.sh [timers]=kinds/timers/bench/costverify.sh
  [protobuf]=kinds/protobuf/bench/protoverify.sh
  [stress]=lab/tools/verify-build.sh [stress-campaigns]=lab/tools/verify-build.sh )
out=$PWD/lab/tools/model/proofs/$tag.tsv; mkdir -p "$(dirname "$out")"; touch "$W/private-records.txt"
priv=$(cd "$(dirname "$private")" && pwd)/$(basename "$private")
echo "# $tag: the private part of the proof (records of branches that are not pushable)" > "$priv"
{ echo "# $tag: the tools at $(git -C "$repo" rev-parse --short=12 "$ref"), joined with every library's last commit, each record of the series"
  echo "# $* rebuilt and compared by its verify script (lab/tools/model/prove.sh, $(date -u +%F)); previous: $(basename "$prev")"
  echo "# record	result	the verify line	previous version's result"; } > "$out"
cd "$W/tree" || exit 2
worst=0
for series in "$@"; do
    s=${script[${series%%/*}]}   # a series, or a directory of one (stress/2026-12-02: the stress records the tools rebuild)
    # records only: a file with an image checksum (a ledger file under records/ is not one)
    recs=$(find "records/$series" -name '*.json' | sort | while read -r f; do python3 -I -c "import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if any(k in d for k in ('image_sha256','images_sha256','images','rows')) else 1)" "$f" && echo "$f"; done)
    for g in $(for r in $recs; do dirname "$(dirname "$r")"; done | sort -u); do
        mine=$(for r in $recs; do [ "$(dirname "$(dirname "$r")")" = "$g" ] && echo "$r"; done)
        log=$(python3 -I -B "$W/parts/tools/lab/tools/model/verifyline.py" --log "$W" "$series" "$g")   # one per series and group
        case $series in   # the libraries' copies a series' script may take, as check-lib.sh gives them
            crc) from=${VL_CRC_LIBS_FROM:-$HOME/vl-next/kind-crc} ;;
            pools|pools-isr) from=${VL_POOLS_LIBS_FROM:-$HOME/vl-next/kind-pools} ;;
            timers|timers-isr) from=${VL_TIMERS_LIBS_FROM:-$HOME/vl-scratch/kind-timers-libs} ;;
            protobuf) from=${VL_PROTOBUF_LIBS_FROM:-$HOME/vl-scratch/kind-protobuf-libs} ;;
            *) from=${VL_LIBS_FROM:-} ;;
        esac
        [ -d "$from" ] || from=""
        VL_KEEP=1 VL_LIBS_FROM=$from VL_TIMERS_LIBS_FROM=$from VL_PROTOBUF_LIBS_FROM=$from VL_TREE=1 VL_REPO="$W/tree" bash "$s" $mine > "$log" 2>&1
        for r in $mine; do
            name="$(basename "$(dirname "$r")")/$(basename "$r" .json)"
            line=$(python3 -I -B "$W/parts/tools/lab/tools/model/verifyline.py" "$log" "$r" || true)   # "<dir>/<name>: " or the bare "<name>: "
            res=$(sed -E 's/^\S+: (MATCH|DIFFERS).*/\1/' <<<"$line"); [ -n "$line" ] || res="not checked"
            [ "$res" = MATCH ] || worst=1
            p=$(awk -F'\t' -v r="$r" '$1==r {print $3; exit}' "$prev")
            dest=$out; grep -qx "$r" "$W/private-records.txt" && dest=$priv
            printf '%s\t%s\t%s\t%s\n' "$r" "$res" "${line:-$(tail -n 1 "$log")}" "${p:--}" >> "$dest"
        done
    done
done
# ownership, by names and by reads
cd "$W" || exit 2
python3 -I -B "$W/parts/tools/lab/tools/model/linescan.py" "${owners[@]}" > "$W/linescan.txt" 2>&1 || worst=1
kept=$(grep -h -o -E '(kept: |build kept in )\S+' "$W"/verify-*.log | awk '{print $NF}' | sort -u)
python3 -I -B "$W/parts/tools/lab/tools/model/readinv.py" $kept -- "${owners[@]}" > "$W/readinv.txt" 2>&1 || worst=1
# every tools script against what a release would not have: the lab's files and the private branches' whole files
# (unreleased) vs the public part of the joined tree (released), with the reviewed list refscan-allow.tsv
git -C "$repo" rev-parse -q --verify refs/heads/lab >/dev/null || { echo "prove: no lab branch in $repo (refscan)"; exit 2; }
(cd "$W/tree" && find . -type f | sed 's#^\./##' | sort) > "$W/tree-paths.txt"
: > "$W/private-files.txt"
for b in $(git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/lib refs/heads/held+*); do
    grep -qx "$b" "$pushable" && continue
    (cd "$W/parts/${b//\//_}" && find libs -path '*/files/*' -type f | sed -E 's#^libs/[^/]+/(common|-|[^/]+/[^/]+)/files/##') >> "$W/private-files.txt"
done
sort -u "$W/private-files.txt" | comm -23 "$W/tree-paths.txt" - > "$W/released.txt"
{ git -C "$repo" ls-tree -r --name-only refs/heads/lab; cat "$W/private-files.txt"; } | sort -u > "$W/unreleased.txt"
python3 -I -B "$W/parts/tools/lab/tools/model/refscan.py" "$W/parts/tools" "$W/released.txt" "$W/unreleased.txt" \
    "$W/parts/tools/lab/tools/model/refscan-allow.tsv" > "$W/refscan.txt" 2>&1 || worst=1
echo "# ownership: $(tail -n 1 "$W/linescan.txt"); $(tail -n 1 "$W/readinv.txt"); $(tail -n 1 "$W/refscan.txt")" >> "$out"
# the host side (host-side.txt: runner, decoders, record writers and checks): every file of it changed since the
# previous tag (VL_HOSTSIDE_BASE_TREE: since a whole tree instead, once) must have a row in proofs/TAG-host-side.tsv
if [ -n "${VL_HOSTSIDE_BASE_TREE:-}" ]; then hargs=(--trees "$VL_HOSTSIDE_BASE_TREE" "$W/tree"); hsince=${VL_HOSTSIDE_BASE_NAME:-a tree}
else hsince=$(basename "$prev" .tsv); hargs=(--git "$repo" "$hsince" "$ref"); fi
python3 -I -B "$W/parts/tools/lab/tools/model/hostside.py" "$W/parts/tools/lab/tools/model/host-side.txt" \
    "$W/parts/tools/lab/tools/model/proofs/$tag-host-side.tsv" "${hargs[@]}" > "$W/hostside.txt" 2>&1 || worst=1
{ grep '^host side: ' "$W/hostside.txt" | sed 's/^/# /'; echo "# $(tail -n 1 "$W/hostside.txt" | sed "s| since [^,]*,| since $hsince,|")"; } >> "$out"
[ "${PROVE_KEEP:-0}" = 1 ] || for k in $kept; do rm -rf "${k:?}"; done
n=$(cat "$out" "$priv" | grep -vc '^#'); m=$(cat "$out" "$priv" | grep -c $'\tMATCH\t')
sed -i "2s|\$| ; wall $((SECONDS - t0)) s|" "$out"
echo "# libraries:$libs" >> "$priv"
echo "# $(grep -vc '^#' "$priv") records of private branches in the private part (lab)" >> "$out"
nc=$(cat "$out" "$priv" | grep -c $'\tnot checked\t')
echo "prove $tag: $m of $n MATCH, wall $((SECONDS - t0)) s ($out; work $W)"
# a record without its verify line fails the proof, loudly (the reviewer, 2026-12-09)
[ "$nc" = 0 ] || { echo "prove $tag: FAILED: $nc records not checked (no verify line of theirs in the log)"; worst=1; }
[ "$m" = "$n" ] || worst=1
exit $worst
