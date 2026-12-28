#!/bin/bash
# release.sh REPO OUT PUSHABLE BRANCH_REF [LIB_BRANCH...]: assemble a release (LAYOUT.md) into OUT/tree and commit it.
#   - tools: the newest tools-v* tag (a version with its proof); site: its tip; the archives: the paths each lists in
#     its ARCHIVE-OWNS; each LIB_BRANCH (default: every lib/* branch PUSHABLE names) at its last passed check: the newest
#     first-parent commit whose message says "rebuilds identical at" (or "the check passed at") its own parent, i.e. a ledger commit of roll.sh; a
#     branch without one is left out and said so; the branch's tip instead when every first-parent commit after that
#     ledger commit changes only page fragments or configuration directories (libs/<lib>/<kind>/<unit>/page/,
#     .../configs/, .../use-read.tsv and .../unit.tsv: never a build input; the reviewer, 2026-12-08 and 2026-12-09): its ledger lines
#     still name the ledger commit, so every record's ground is the same;
#   - a branch PUSHABLE (lab/model/pushable.txt) does not name is refused (exit 3): held material is never released;
#   - when the newest tag moves lines to a library (lab/tools/model/moves/<tag>.txt), the release waits (exit 4) until
#     that library has rolled to the tag; join.py's identical duplicates of a move under way are printed;
#   - join.py puts the tree together; each unit's ledger.tsv goes to records/ledger/libs/<lib>/<kind>/<unit>.tsv;
#   - OUT/tree/RELEASE names what went in: "tools <tag> <commit>", "site <commit>", "archive <name> <commit>",
#     "lib <lib> <commit> <tools tag it passed on>" (<lib>: the name under libs/);
#   - each released library's own files that are not tree files (libs/<lib>/<kind>/<unit>/unit.tsv, page/, ledger.tsv)
#     are copied to the tree's libs/<lib>/ as they are: the pages read them;
#   - the commit: git commit-tree of OUT/tree with every one of those commits and BRANCH_REF's last release as
#     parents; BRANCH_REF (e.g. refs/heads/release) is set to it. The output lock is the release gate's (site), not here;
#   - before the commit, the tree's committed generator output is made again from the tree (site/gate/regenerate.sh,
#     the reviewer's ruling 2026-12-08: release-3's committed RESULTS.md carried an older run's tools cells), with the
#     lab branch's files as the gate's LAB; a site without regenerate.sh, or a generator that fails, stops the release
#     (exit 1, nothing committed); the files it changed are named;
#   - the commit, and the tag RELEASE_TAG (e.g. release-4; optional) on it, are made as the project (verified-libs
#     <contact@verified-libs.org>) whatever git's own identity is; the tag's tagger is checked, and on any fault neither
#     the tag nor BRANCH_REF is set. Environment: TMPDIR (default OUT/tmp), RELEASE_TAG;
#     RELEASE_TOOLS (a tools-v* tag to take instead of the newest one; a library whose check passed on a newer tag than
#     it stops the release, exit 4: its commits would bring that tag's in).
set -u
PROJ_NAME=verified-libs PROJ_EMAIL=contact@verified-libs.org
export GIT_AUTHOR_NAME=$PROJ_NAME GIT_AUTHOR_EMAIL=$PROJ_EMAIL GIT_COMMITTER_NAME=$PROJ_NAME GIT_COMMITTER_EMAIL=$PROJ_EMAIL
# Test trees (tag.sh's, never a release): TREE_ONLY=1 stops after regenerate.sh (no commit, ref or tag; RELEASE_TAG is
#   refused); with it, TOOLS_REF (a tools commit instead of the newest tools-v* tag) and TIPS=1 (every library branch at
#   its tip instead of its last passed check; TIPS_MAP "lib/<lib>:<ref> ..." takes that library at another commit
#   under its own name, update.sh's measuring tree). Without TREE_ONLY they are refused (tools-v1.20.0, v1.21).
[ $# -ge 4 ] || { sed -n '2,21p' "$0" >&2; exit 2; }
if [ -z "${TREE_ONLY:-}" ] && [ -n "${TOOLS_REF:-}${TIPS:-}" ]; then echo "release: TOOLS_REF and TIPS only with TREE_ONLY=1" >&2; exit 2; fi
[ -z "${TREE_ONLY:-}" ] || [ -z "${RELEASE_TAG:-}" ] || { echo "release: TREE_ONLY makes no tag" >&2; exit 2; }
repo=$1; out=$2; pushable=$3; bref=$4; shift 4
[ ! -e "$out" ] || { echo "release: $out exists" >&2; exit 2; }
rtag=${RELEASE_TAG:-}
[ -z "$rtag" ] || [[ $rtag == release-[0-9]* ]] || { echo "release: RELEASE_TAG $rtag is not release-N" >&2; exit 2; }
[ -z "$rtag" ] || ! git -C "$repo" rev-parse -q --verify "refs/tags/$rtag" >/dev/null || { echo "release: $rtag exists" >&2; exit 2; }
HERE=$(cd "$(dirname "$0")" && pwd); t0=$SECONDS
g() { git -C "$repo" "$@"; }
libs=("$@"); [ ${#libs[@]} -gt 0 ] || mapfile -t libs < <(grep '^lib/' "$pushable")
for b in "${libs[@]}"; do grep -qx "$b" "$pushable" || { echo "release: $b is not pushable; never in a release" >&2; exit 3; }; done
if [ -n "${TOOLS_REF:-}" ]; then tag=$TOOLS_REF; else tag=${RELEASE_TOOLS:-$(g tag -l 'tools-v*' --sort=-v:refname | head -n 1)}; fi
[ -z "${RELEASE_TOOLS:-}" ] || { [[ $tag == tools-v* ]] && g rev-parse -q --verify "refs/tags/$tag" >/dev/null; } || { echo "release: RELEASE_TOOLS $tag is no tools tag" >&2; exit 2; }
tc=$(g rev-parse "$tag^{commit}")
mkdir -p "$out/parts"
x() { mkdir -p "$out/parts/$1"; g archive "$2" ${3:-} | tar -x -C "$out/parts/$1"; }
x tools "$tc"; x site refs/heads/site
parents=(-p "$tc" -p "$(g rev-parse refs/heads/site)")
manifest="tools $tag ${tc:0:12}
site $(g rev-parse --short=12 refs/heads/site)"
dirs=("$out/parts/tools" "$out/parts/site")
for a in $(g for-each-ref --format='%(refname:short)' refs/heads/archive); do
    grep -qx "$a" "$pushable" || continue
    x "${a//\//_}" "refs/heads/$a"; dirs+=("$out/parts/${a//\//_}"); parents+=(-p "$(g rev-parse "refs/heads/$a")")
    manifest="$manifest
archive ${a#archive/} $(g rev-parse --short=12 "refs/heads/$a")"
done
# a library's last passed check: a ledger commit whose message names its own parent as "rebuilds identical at", or
# roll.sh's commit of a passed check with no new line, which names its own parent as "the check passed at" (a bare
# merge is never one: roll.sh writes that commit only after the passed check; the reviewer, 2026-12-15)
ledgercommit() { g log --first-parent --format='%H %P%x09%s' "refs/heads/$1" | while IFS=$'\t' read -r hp s; do
    set -- $hp; case $s in
        *": ledger: each record rebuilds identical at "*) a=${s#*identical at } ;;
        *": ledger: no new line; the check passed at "*) a=${s#*the check passed at } ;;
        *) continue ;; esac
    [ "$(cut -c1-12 <<<"$a")" = "${2:0:12}" ] && { echo "$1"; break; }; done; }
# the commit released: the ledger commit, or the tip when every first-parent commit after it changes page fragments or
# configuration directories only (configs/<id>/use.json and results/, written from records; use-read.tsv)
# (each against its first parent; a merge counts by its first parent too, so a tools merge is never page-only)
releasable() { local l c f m; if [ -n "${TIPS:-}" ]; then
        # TIPS_MAP "lib/<lib>:<ref> ...": that library at another commit under its own name (update.sh's measuring tree)
        for m in ${TIPS_MAP:-}; do [ "${m%%:*}" = "$1" ] && { g rev-parse "${m#*:}"; return 0; }; done
        g rev-parse "refs/heads/$1"; return 0; fi
    l=$(ledgercommit "$1"); [ -n "$l" ] || return 0
    for c in $(g rev-list --first-parent "$l..refs/heads/$1"); do
        f=$(g diff-tree --no-commit-id --name-only -r "$c^1" "$c" | grep -cvE '^libs/[^/]+/[^/]+/[^/]+/(page/|configs/|use-read\.tsv$|unit\.tsv$)')
        [ "$f" = 0 ] || { echo "$l"; return 0; }
    done
    g rev-parse "refs/heads/$1"; }
# the newest tag's owner moves to a library: that library must have rolled to the tag first (moves/<tag>.txt)
mv="$out/parts/tools/lab/tools/model/moves/$tag.txt"
# a test tree (TREE_ONLY with MOVES_TAG): a library that has not rolled to MOVES_TAG's moves gets its carry laid over its
# part below (carry.py), so the tree is the one the rolls will give; no wait
overlay=()
if [ -n "${TREE_ONLY:-}" ] && [ -n "${MOVES_TAG:-}" ] && [ -f "$out/parts/tools/lab/tools/model/moves/$MOVES_TAG.carry.tsv" ]; then
    for b in $({ grep -v '^#' "$out/parts/tools/lab/tools/model/moves/$MOVES_TAG.carry.tsv"; git -C "$repo" show "refs/heads/lab:lab/model/moves/$MOVES_TAG.carry.tsv" 2>/dev/null | grep -v '^#'; } | cut -f1 | sort -u); do
        g merge-base --is-ancestor "$tc" "refs/heads/$b" 2>/dev/null || overlay+=("$b")
    done
    mv=/nonexistent
fi
if [ -f "$mv" ]; then
    for b in $(grep -v '^#' "$mv" | cut -f1); do
        r=$(releasable "$b")
        [ -n "$r" ] && g merge-base --is-ancestor "$tc" "$r" \
            || { echo "release: waits: $b has not rolled to $tag, and $tag moves lines to it ($(grep "^$b	" "$mv" | cut -f2))"; exit 4; }
    done
fi
n=0
for b in "${libs[@]}"; do
    ref=$(releasable "$b")
    [ -n "$ref" ] || { echo "release: $b has no passed check; left out"; continue; }
    [ "$ref" = "$(g rev-parse "refs/heads/$b")" ] || echo "release: $b at its last passed check ${ref:0:12}, not its tip"
    l=$(ledgercommit "$b"); [ "$ref" = "$l" ] || echo "release: $b at its tip ${ref:0:12}: page fragments only since its ledger commit ${l:0:12}"
    d=$(g describe --tags --abbrev=0 --match 'tools-v*' "$ref")
    [ -z "${RELEASE_TOOLS:-}" ] || [ "$(printf '%s\n' "$d" "$tag" | sort -V | tail -n 1)" = "$tag" ] \
        || { echo "release: $b passed on $d, newer than the named $tag: it would bring that version in" >&2; exit 4; }
    x "${b//\//_}" "$ref" libs; dirs+=("$out/parts/${b//\//_}"); parents+=(-p "$ref")
    if printf '%s\n' "${overlay[@]}" | grep -qx "$b"; then
        cy=$(mktemp -d "$out/carry.XXXXXX")
        VL_CARRY_REF=$tc python3 -I -B "$out/parts/tools/lab/tools/model/carry.py" "$repo" "$MOVES_TAG" "$b" "$cy" --onto "$out/parts/${b//\//_}" \
            || { echo "release: the carry of $MOVES_TAG for $b failed" >&2; exit 2; }
        cp -a "$cy/." "$out/parts/${b//\//_}/"; echo "release: tree only: $b gets $MOVES_TAG's carry (not rolled yet)"
    fi
    manifest="$manifest
lib $(g ls-tree --name-only "$ref" libs/ | sed 's|^libs/||' | head -n 1) ${ref:0:12} $d"; n=$((n+1))
done
python3 -I -B "$out/parts/tools/lab/tools/model/join.py" "$out/tree" "${dirs[@]}" > "$out/join.log" || { echo "release: join failed: $(tail -n 1 "$out/join.log")"; exit 2; }
grep 'duplicate, identical' "$out/join.log" | sed 's/^join:/release:/'
# the libraries' own files under libs/ (not files/ or frag/, which join.py put at their tree paths)
for p in "$out"/parts/lib_*; do
    (cd "$p" && find libs -type f ! -path '*/files/*' ! -path '*/frag/*') | while read -r f; do
        mkdir -p "$out/tree/$(dirname "$f")"; cp "$p/$f" "$out/tree/$f"; done
done
for led in $(cd "$out/parts" && find . -path '*/libs/*/ledger.tsv' | sed 's|^\./||'); do
    rel=${led#*/libs/}; dst="$out/tree/records/ledger/libs/${rel%/ledger.tsv}.tsv"
    mkdir -p "$(dirname "$dst")"; cp "$out/parts/$led" "$dst"
done
printf '%s\n' "$manifest" > "$out/tree/RELEASE"
# the committed generator output made again from this tree (site/gate/regenerate.sh), before the commit
[ -f "$out/tree/site/gate/regenerate.sh" ] || { echo "release: the site part has no site/gate/regenerate.sh; nothing committed" >&2; exit 1; }
mkdir -p "$out/lab" "$out/tmp"; g archive refs/heads/lab | tar -x -C "$out/lab" || exit 2
TMPDIR=${TMPDIR:-$out/tmp} bash "$out/tree/site/gate/regenerate.sh" "$out/tree" --lab "$out/lab" > "$out/regenerate.log" 2>&1 \
    || { tail -n 5 "$out/regenerate.log" >&2; echo "release: regenerate.sh failed; nothing committed (log $out/regenerate.log)" >&2; exit 1; }
sed 's/^/release: regenerate: /' "$out/regenerate.log"
if [ -n "${TREE_ONLY:-}" ]; then
    echo "release: tree only: $out/tree, $tag, $n libraries, $(cd "$out/tree" && find . -type f | wc -l) files, $((SECONDS - t0)) s"; exit 0
fi
prev=$(g rev-parse -q --verify "$bref" || true); [ -z "$prev" ] || parents+=(-p "$prev")
ix=$(mktemp "$out/ix.XXXXXX"); rm -f "$ix"
GIT_INDEX_FILE=$ix g --work-tree="$out/tree" add -A -f . >/dev/null
t=$(GIT_INDEX_FILE=$ix g write-tree); rm -f "$ix"
c=$(g commit-tree "$t" "${parents[@]}" -m "release: $tag, $n libraries (RELEASE names each commit)")
if [ -n "$rtag" ]; then
    g -c user.name=$PROJ_NAME -c user.email=$PROJ_EMAIL tag -a "$rtag" "$c" -m "$rtag: $tag, $n libraries (RELEASE names each commit)" || exit 2
    [ "$(g cat-file tag "refs/tags/$rtag" | sed -n 's/^tagger \(.*>\) .*/\1/p')" = "$PROJ_NAME <$PROJ_EMAIL>" ] \
        || { g tag -d "$rtag" >/dev/null; echo "release: $rtag's tagger is not the project; tag removed, $bref not set" >&2; exit 1; }
fi
g update-ref "$bref" "$c"
echo "release: ${c:0:12} at $bref${rtag:+ (tag $rtag)}, $tag, $n libraries, $(cd "$out/tree" && find . -type f | wc -l) files, $((SECONDS - t0)) s (tree $out/tree)"
