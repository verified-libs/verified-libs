#!/bin/bash
# roll.sh REPO WT TAG [BRANCH...]: roll a tools version into one library (LAYOUT.md): in WT, a worktree of the library's
# branch in REPO, merge TAG (a real merge), check the branch alone from a clean clone (check-lib.sh; BRANCH...: the
# branches it joins, e.g. a held helper), and on a pass commit the ledger's new lines (each record "rebuilds identical
# at" the merge commit, on TAG), or with no new line an empty commit "the check passed at" it. On a failure the merge is undone, the branch stays on its old tools, and the check's
# lines are left in the work directory for lab/model/checks.tsv (a DIFFERS check is logged there, never on the branch).
# With TAG "-" nothing is merged: the branch as it is gets its check and ledger lines (the first check of a branch).
set -u
[ $# -ge 3 ] || { sed -n '2,8p' "$0" >&2; exit 2; }
# the merge and ledger commits are the project's, whatever git's own identity is (tools-v1.21.26; before, git's own:
# the repository's user, a personal address, on 40 commits of the public history, 2026-12-16 to 12-20), as release.sh
export GIT_AUTHOR_NAME=verified-libs GIT_AUTHOR_EMAIL=contact@verified-libs.org GIT_COMMITTER_NAME=verified-libs GIT_COMMITTER_EMAIL=contact@verified-libs.org
repo=$1; wt=$2; tag=$3; shift 3
HERE=$(cd "$(dirname "$0")" && pwd)
br=$(git -C "$wt" symbolic-ref --short HEAD) || exit 2
before=$(git -C "$wt" rev-parse HEAD); t0=$SECONDS
# an owner move of the tag (LAYOUT.md): CARRY (a directory laid over the worktree: the lines and files the library
# takes over) and CARRY_RM (a file of paths it gives up) go into the merge commit itself, so the branch goes in one step
# from the old tools with the old owners to the new tools with the new ones
# From tools-v1.20.0 the carry is made from the tools (carry.py, moves/TAG.carry.tsv) when none is given
if [ "$tag" != - ] && [ -z "${CARRY:-}" ] && git -C "$repo" cat-file -e "$tag:lab/tools/model/moves/$tag.carry.tsv" 2>/dev/null \
   && { git -C "$repo" show "$tag:lab/tools/model/moves/$tag.carry.tsv"; git -C "$repo" show "refs/heads/lab:lab/model/moves/$tag.carry.tsv" 2>/dev/null; } | cut -f1 | grep -qx "$br"; then
    CARRY=$(mktemp -d "${TMPDIR:-/tmp}/carry.XXXXXX") || exit 2
    git -C "$repo" show "$tag:lab/tools/model/carry.py" > "$CARRY.py" || exit 2
    python3 -I "$CARRY.py" "$repo" "$tag" "$br" "$CARRY" --onto "$wt" || { echo "roll $br: carry.py failed"; exit 2; }
fi
if [ "$tag" != - ]; then
    if [ -n "${CARRY:-}${CARRY_RM:-}" ]; then
        git -C "$wt" merge -q --no-commit --no-ff "$tag" || { git -C "$wt" merge --abort; echo "roll $br: the merge of $tag failed"; exit 2; }
        [ -z "${CARRY:-}" ] || cp -a "$CARRY/." "$wt/"
        [ -z "${CARRY_RM:-}" ] || while read -r f; do [ -n "$f" ] && git -C "$wt" rm -q "$f"; done < "$CARRY_RM"
        git -C "$wt" add -A libs
        git -C "$wt" commit -qm "$br: $tag merged in, with its owner moves" || { echo "roll $br: the merge commit failed"; exit 2; }
    else
        git -C "$wt" merge -q --no-edit -m "$br: $tag merged in" "$tag" || { git -C "$wt" merge --abort; echo "roll $br: the merge of $tag failed"; exit 2; }
    fi
fi
use=$tag; [ "$use" != - ] || use=$(git -C "$wt" describe --tags --abbrev=0 --match 'tools-v*' HEAD 2>/dev/null || echo tools-untagged)
export WORK=${WORK:-$(mktemp -d "${TMPDIR:-/tmp}/roll.XXXXXX")}
bash "$HERE/check-lib.sh" "$repo" "$br" "$@"; rc=$?
if [ $rc != 0 ]; then
    [ "$tag" = - ] || git -C "$wt" reset -q --hard "$before"
    echo "roll $br: check failed (rc $rc), the branch stays at ${before:0:12} ($((SECONDS - t0)) s; results $WORK/results.tsv)"
    exit 1
fi
c=$(git -C "$wt" rev-parse HEAD)
python3 -I -B "$HERE/ledger.py" "$wt" "$WORK/results.tsv" "$c" "$use" "$((SECONDS - t0))" || exit 2
git -C "$wt" add -A libs
# no new line (the reviewer, 2026-12-14): every record stays at its earlier tag or has no image checksum; the roll passes
# with an empty commit of its own over the merge, written only after the passed check, so that release.sh knows a
# passed roll from a bare merge (a roll killed before its check's end); it says the check passed, not that records
# rebuilt identical (the reviewer, 2026-12-15)
if git -C "$wt" diff --cached --quiet -- libs; then
    git -C "$wt" commit -q --allow-empty -m "$br: ledger: no new line; the check passed at ${c:0:12} ($use): every record stays at its earlier tag or has no image checksum" \
        || { echo "roll $br: the commit of the passed check failed"; exit 2; }
    echo "roll $br: on $use, no new ledger lines (every record stays at its earlier tag or has no image checksum), the check passed at ${c:0:12}, $((SECONDS - t0)) s"
    exit 0
fi
git -C "$wt" commit -qm "$br: ledger: each record rebuilds identical at ${c:0:12} ($use)" \
    || { echo "roll $br: the ledger commit failed (its lines are staged in $wt)"; exit 2; }
echo "roll $br: on $use, rebuilds identical at ${c:0:12}, $((SECONDS - t0)) s"
