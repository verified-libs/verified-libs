#!/bin/bash
# tag.sh REPO TOOLS_REF TAG PREV_TAG PUSHABLE [-- TEST [ARG...] [-- TEST [ARG...]]...]: tag a tools version (LAYOUT.md,
# the owner, 2026-12-07 evening): on its static checks and tests, without rebuilding the records. A library tests the
# tools when it takes them (its roll: check-lib.sh with readinv on its own builds); a full or partial rebuild of every
# record (prove.sh) is an option run on demand, not a condition of a tag.
#   static checks, on the parts of TOOLS_REF and every library, held and helper branch's last commit in REPO:
#     linescan.py (no line of one owner names another's file, pin or generated code), refscan.py (no tools script names
#     a file no released branch holds, but the reviewed list), hostside.py (every host-side file changed since PREV_TAG
#     has a reviewed row in proofs/TAG-host-side.tsv; VL_HOSTSIDE_BASE_TREE: since a whole tree instead, once),
#     carried.py (each proof proofs/TAG-carried.tsv carries: no build input of its series changed since, but reviewed
#     host-side files; tools-v1.4.2);
#   the model tools' own tests (no builds): test_split_join, test_ledger, test_stays, test_linescan, test_readinv, test_refscan,
#     test_hostside, test_verifyline, test_carried;
#   each TEST given after "--" (a changed check or build script's test on real builds, e.g. test_ground.sh ...), run
#     from TOOLS_REF's checkout (the current directory); test_ground.sh must be one of them (from tools-v1.3.3).
# Every one must pass; then the annotated tag TAG is set on TOOLS_REF with the results as its message. Exit 0 tagged,
# 1 a check or test failed (no tag), 2 could not run. Environment: WORK (default a new directory under ${TMPDIR:-/tmp}),
# TAG_NOTE (a file whose text goes into the tag message before the results: a change of what a check decides).
set -u
# the tag is made as the project whatever git's own identity is (the reviewer, 2026-12-08: the tags up to tools-v1.3.1
# carried git's default, a personal address), and its tagger is checked
PROJ_NAME=verified-libs PROJ_EMAIL=contact@verified-libs.org
export LC_ALL=C   # sort and comm in one byte order (the lists of paths below)
[ $# -ge 5 ] || { sed -n '2,20p' "$0" >&2; exit 2; }
repo=$1; ref=$2; tag=$3; prevtag=$4; pushable=$5; shift 5
[ "${1:-}" = -- ] && shift
# test_ground is a precondition of a tag (the reviewer, 2026-12-08): the release gate's step repeat reads its passing
# line from the tag's message, so a tag without it could not be released
printf '%s\n' "$@" | grep -q '\(^\|/\)test_ground\.sh$' \
    || { echo "tag: no test_ground.sh among the tests after \"--\" (the gate's repeat step reads its line from the tag)" >&2; exit 2; }
here=$PWD
[ "$(git -C "$here" rev-parse HEAD)" = "$(git -C "$repo" rev-parse "$ref")" ] || { echo "tag: the current directory is not a checkout of $ref" >&2; exit 2; }
git -C "$repo" rev-parse -q --verify "refs/tags/$tag" >/dev/null && { echo "tag: $tag exists" >&2; exit 2; }
W=${WORK:-$(mktemp -d "${TMPDIR:-/tmp}/tag.XXXXXX")} || exit 2
mkdir -p "$W/parts/tools"; t0=$SECONDS; worst=0; res=()
git -C "$repo" archive "$ref" | tar -x -C "$W/parts/tools" || exit 2
dirs=("$W/parts/tools"); owners=("tools=$W/parts/tools"); : > "$W/private-files.txt"
for b in $(git -C "$repo" for-each-ref --format='%(refname:short)' refs/heads/lib refs/heads/held+*); do
    d="$W/parts/${b//\//_}"; mkdir -p "$d"; git -C "$repo" archive "$b" libs | tar -x -C "$d"; dirs+=("$d"); owners+=("$b=$d")
    grep -qx "$b" "$pushable" || (cd "$d" && find libs -path '*/files/*' -type f | sed -E 's#^libs/[^/]+/(common|-|[^/]+/[^/]+)/files/##') >> "$W/private-files.txt"
done
M=$W/parts/tools/lab/tools/model
python3 -I -B "$M/join.py" "$W/tree" "${dirs[@]}" > "$W/join.log" || { echo "tag: join failed: $(tail -n 1 "$W/join.log")"; exit 2; }
run() {   # NAME CMD...: one check or test, its last line kept
    local name=$1; shift; local t=$SECONDS
    "$@" > "$W/$name.txt" 2>&1; local rc=$?
    [ $rc = 0 ] || worst=1
    res+=("$name: $([ $rc = 0 ] && echo ok || echo "FAILED (rc $rc)"): $(tail -n 1 "$W/$name.txt") ($((SECONDS - t)) s)")
    echo "${res[-1]}"
}
run linescan python3 -I -B "$M/linescan.py" "${owners[@]}"
git -C "$repo" rev-parse -q --verify refs/heads/lab >/dev/null || { echo "tag: no lab branch in $repo (refscan)"; exit 2; }
(cd "$W/tree" && find . -type f | sed 's#^\./##' | sort) > "$W/tree-paths.txt"
sort -u "$W/private-files.txt" | comm -23 "$W/tree-paths.txt" - > "$W/released.txt"
{ git -C "$repo" ls-tree -r --name-only refs/heads/lab; cat "$W/private-files.txt"; } | sort -u > "$W/unreleased.txt"
run refscan python3 -I -B "$M/refscan.py" "$W/parts/tools" "$W/released.txt" "$W/unreleased.txt" "$M/refscan-allow.tsv"
if [ -n "${VL_HOSTSIDE_BASE_TREE:-}" ]; then
    run hostside python3 -I -B "$M/hostside.py" "$M/host-side.txt" "$M/proofs/$tag-host-side.tsv" --trees "$VL_HOSTSIDE_BASE_TREE" "$W/tree"
else
    run hostside python3 -I -B "$M/hostside.py" "$M/host-side.txt" "$M/proofs/$tag-host-side.tsv" --git "$repo" "$prevtag" "$ref"
fi
run carried python3 -I -B "$M/carried.py" "$repo" "$tag" "$ref" "$M/proofs/$tag-carried.tsv" "$M/proofs/$tag-host-side.tsv" \
    "$M/build-inputs.tsv"
for t in test_split_join test_ledger test_stays test_linescan test_readinv test_refscan test_hostside test_verifyline test_carried; do run "$t" bash "$M/$t.sh"; done
i=0
while [ $# -gt 0 ]; do
    cmd=(); while [ $# -gt 0 ] && [ "$1" != -- ]; do cmd+=("$1"); shift; done; [ "${1:-}" = -- ] && shift
    i=$((i + 1)); run "test$i-$(basename "${cmd[0]}" .sh)" "${cmd[@]}"
done
summary="$tag: $([ $worst = 0 ] && echo "tagged" || echo "NOT tagged"), $(git -C "$repo" rev-parse --short=12 "$ref"), wall $((SECONDS - t0)) s (work $W)"
printf '%s\n' "${res[@]}" "$summary"
if [ $worst = 0 ]; then
    msg=$(printf '%s: tagged on its static checks and tests (lab/tools/model/tag.sh; no rebuild of the records: a library\ntests these tools when it takes them)\n\n' "$tag"
          # TAG_NOTE (a file): what this version changes in what a check decides, in plain words, before the results
          [ -z "${TAG_NOTE:-}" ] || { cat "$TAG_NOTE"; printf '\n'; }
          printf '%s\n' "${res[@]}" | sed -E "s# \(work [^)]*\)##; s#$W/##g; s#${VL_HOSTSIDE_BASE_TREE:-/nonexistent}#${VL_HOSTSIDE_BASE_NAME:-a whole tree}#g; s#$HOME/#~/#g")
    GIT_COMMITTER_NAME=$PROJ_NAME GIT_COMMITTER_EMAIL=$PROJ_EMAIL git -C "$repo" -c user.name=$PROJ_NAME -c user.email=$PROJ_EMAIL \
        tag -a "$tag" "$ref" -m "$msg" || exit 2
    [ "$(git -C "$repo" cat-file tag "refs/tags/$tag" | sed -n 's/^tagger \(.*>\) .*/\1/p')" = "$PROJ_NAME <$PROJ_EMAIL>" ] \
        || { git -C "$repo" tag -d "$tag" >/dev/null; echo "tag: $tag's tagger is not the project; tag removed" >&2; exit 2; }
fi
exit $worst
