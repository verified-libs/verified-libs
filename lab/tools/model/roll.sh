#!/bin/bash
# roll.sh REPO WT TAG [BRANCH...]: roll a tools version into one library (LAYOUT.md): in WT, a worktree of the library's
# branch in REPO, merge TAG (a real merge), check the branch alone from a clean clone (check-lib.sh; BRANCH...: the
# branches it joins, e.g. a held helper), and on a pass commit the ledger's new lines (each record "rebuilds identical
# at" the merge commit, on TAG). On a failure the merge is undone, the branch stays on its old tools, and the check's
# lines are left in the work directory for lab/model/checks.tsv (a DIFFERS check is logged there, never on the branch).
# With TAG "-" nothing is merged: the branch as it is gets its check and ledger lines (the first check of a branch).
set -u
[ $# -ge 3 ] || { sed -n '2,8p' "$0" >&2; exit 2; }
repo=$1; wt=$2; tag=$3; shift 3
HERE=$(cd "$(dirname "$0")" && pwd)
br=$(git -C "$wt" symbolic-ref --short HEAD) || exit 2
before=$(git -C "$wt" rev-parse HEAD); t0=$SECONDS
if [ "$tag" != - ]; then
    git -C "$wt" merge -q --no-edit -m "$br: $tag merged in" "$tag" || { git -C "$wt" merge --abort; echo "roll $br: the merge of $tag failed"; exit 2; }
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
git -C "$wt" commit -qm "$br: ledger: each record rebuilds identical at ${c:0:12} ($use)"
echo "roll $br: on $use, rebuilds identical at ${c:0:12}, $((SECONDS - t0)) s"
