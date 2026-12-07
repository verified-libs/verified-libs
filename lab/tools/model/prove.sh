#!/bin/bash
# prove.sh REPO TOOLS_REF TAG PREV_PROOF SERIES...: the proof of a tools version (LAYOUT.md): the joined tree of TOOLS_REF
# and every library, held and helper branch's last commit in REPO (their libs/ only), each record of the SERIES given
# (records/<series>, e.g. pools-isr timers-isr timers) rebuilt from it by its verify script (VL_TREE=1); the lines go
# to lab/tools/model/proofs/TAG.tsv of the current directory (a worktree of tools), each with PREV_PROOF's line for the
# record. Exit 0 when every record is MATCH; the tag is then set by hand on TOOLS_REF's commit with that file.
# Environment: WORK (default a new directory under ${TMPDIR:-/tmp}), VL_LIB_MIRROR and the verify scripts' own.
set -u
[ $# -ge 5 ] || { sed -n '2,8p' "$0" >&2; exit 2; }
repo=$1; ref=$2; tag=$3; prev=$4; shift 4
W=${WORK:-$(mktemp -d "${TMPDIR:-/tmp}/prove.XXXXXX")} || exit 2
mkdir -p "$W/parts/tools"; t0=$SECONDS
git -C "$repo" archive "$ref" | tar -x -C "$W/parts/tools" || exit 2
dirs=("$W/parts/tools"); libs=""
for b in $(git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/lib refs/heads/held+*); do
    d="$W/parts/${b//\//_}"; mkdir -p "$d"; git -C "$repo" archive "$b" libs | tar -x -C "$d"; dirs+=("$d")
    libs="$libs $b@$(git -C "$repo" rev-parse --short=12 "$b")"
done
python3 -I -B "$W/parts/tools/lab/tools/model/join.py" "$W/tree" "${dirs[@]}" > "$W/join.log" || { echo "prove: join failed"; exit 2; }
declare -A script=( [bench-v2]=firmware/nrf5340-rb-bench/oneverify.sh [crc]=kinds/crc/bench/crcverify.sh
  [pools]=kinds/pools/bench/poolverify.sh [pools-isr]=kinds/pools-isr/bench/isrverify.sh
  [timers-isr]=kinds/timers/bench/timersverify.sh [timers]=kinds/timers/bench/costverify.sh
  [protobuf]=kinds/protobuf/bench/protoverify.sh )
out=$PWD/lab/tools/model/proofs/$tag.tsv; mkdir -p "$(dirname "$out")"
{ echo "# $tag: the tools at $(git -C "$repo" rev-parse --short=12 "$ref"), joined with every library's last commit, each record of the series"
  echo "# $* rebuilt and compared by its verify script (lab/tools/model/prove.sh, $(date -u +%F)); previous: $(basename "$prev")"
  echo "# record	result	the verify line	previous version's result"; } > "$out"
cd "$W/tree" || exit 2
worst=0
for series in "$@"; do
    s=${script[$series]}
    recs=$(find "records/$series" -name '*.json' | sort)
    for g in $(for r in $recs; do dirname "$(dirname "$r")"; done | sort -u); do
        mine=$(for r in $recs; do [ "$(dirname "$(dirname "$r")")" = "$g" ] && echo "$r"; done)
        log="$W/verify-${g//\//_}.log"
        VL_TREE=1 VL_REPO="$W/tree" bash "$s" $mine > "$log" 2>&1
        for r in $mine; do
            name="$(basename "$(dirname "$r")")/$(basename "$r" .json)"
            line=$(grep -m1 -E "^(\S*/)?$name: (MATCH|DIFFERS)" "$log" || true)
            res=$(sed -E 's/^\S+: (MATCH|DIFFERS).*/\1/' <<<"$line"); [ -n "$line" ] || res="not checked"
            [ "$res" = MATCH ] || worst=1
            p=$(awk -F'\t' -v r="$r" '$1==r {print $3; exit}' "$prev")
            printf '%s\t%s\t%s\t%s\n' "$r" "$res" "${line:-$(tail -n 1 "$log")}" "${p:--}" >> "$out"
        done
    done
done
n=$(grep -vc '^#' "$out"); m=$(grep -c $'\tMATCH\t' "$out")
sed -i "2s|\$| ; wall $((SECONDS - t0)) s; libraries:$libs|" "$out"
echo "prove $tag: $m of $n MATCH, wall $((SECONDS - t0)) s ($out; work $W)"
exit $worst
