#!/bin/bash
# test_release.sh REPO PUSHABLE: release.sh's steps of tools-v1.3.2, in a bare clone of REPO whose own identity is another one
# (REPO's refs are never touched; no build, no network):
#   1 a release with RELEASE_TAG: committed and tagged as the project; regenerate.sh ran and named what it changed;
#     a second regenerate.sh on the committed tree changes nothing (the gate's generated-same holds);
#   2 RELEASE_TAG that exists: refused (2) before anything is made;
#   3 a site part without site/gate/regenerate.sh: stops (1), nothing committed, no tag, BRANCH_REF unchanged;
#   4 (tools-v1.3.3) a library whose tip is a page-fragment-only commit over its ledger commit: released at the tip;
#   5 one more commit on it that changes a file outside page/ (unit.tsv): released at its ledger commit again;
#   6 tag.sh without test_ground.sh among its tests: refused (2) before anything is read.
# PUSHABLE: the list of pushable branches, as release.sh takes it. Run from a checkout of tools (its release.sh is
# the one tried).
H=$(cd "$(dirname "$0")" && pwd)
[ $# = 2 ] || { sed -n '2,12p' "$0"; exit 2; }
PUSH=$(realpath "$2")
T=$(mktemp -d "${TMPDIR:-/tmp}/test-release.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
git clone -q --bare "$1" "$T/repo" || exit 2
git -C "$T/repo" config user.name other; git -C "$T/repo" config user.email other@example.invalid
P="verified-libs <contact@verified-libs.org>"
ok=0; n=0
c() { n=$((n+1)); if eval "$2"; then ok=$((ok+1)); echo "ok   $1"; else echo "FAIL $1"; fi; }
r0=$(git -C "$T/repo" rev-parse refs/heads/release)
env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL RELEASE_TAG=release-99 \
    bash "$H/release.sh" "$T/repo" "$T/r1" "$PUSH" refs/heads/release > "$T/r1.txt" 2>&1; rc=$?
tail -n 3 "$T/r1.txt" | sed 's/^/     /'
c1=$(git -C "$T/repo" rev-parse -q --verify refs/heads/release)
c "1 a release: rc 0, BRANCH_REF moved, its parent the last release" '[ $rc = 0 ] && [ "$c1" != "$r0" ] && git -C "$T/repo" rev-list --parents -1 "$c1" | grep -q "$r0"'
c "1 the commit's author and committer are the project" '[ "$(git -C "$T/repo" log -1 --format="%an <%ae>|%cn <%ce>" "$c1")" = "$P|$P" ]'
c "1 the tag release-99: annotated, on the commit, the project's tagger" '[ "$(git -C "$T/repo" cat-file -t refs/tags/release-99)" = tag ] && [ "$(git -C "$T/repo" rev-parse "release-99^{commit}")" = "$c1" ] && git -C "$T/repo" cat-file tag release-99 | grep -qx "tagger $P [0-9]* [-+][0-9]*"'
c "1 regenerate.sh ran and its output is in the release's log" 'grep -q "^release: regenerate: " "$T/r1.txt"'
c "1 the committed tree is the tree regenerate.sh left" '[ "$(git -C "$T/repo" rev-parse "$c1^{tree}")" = "$(cd "$T/r1/tree" && GIT_INDEX_FILE="$T/ix" git --git-dir="$T/repo" --work-tree=. add -A -f . && GIT_INDEX_FILE="$T/ix" git --git-dir="$T/repo" write-tree)" ]'
rm -f "$T/ix"
mkdir -p "$T/tmp" && cp -a "$T/r1/tree" "$T/again" && TMPDIR=$T/tmp bash "$T/again/site/gate/regenerate.sh" "$T/again" --lab "$T/r1/lab" > "$T/again.txt" 2>&1; rc=$?
c "1 regenerate.sh again on the committed tree: rc 0, no file differs" '[ $rc = 0 ] && diff -rq "$T/r1/tree" "$T/again" >/dev/null'
env RELEASE_TAG=release-99 bash "$H/release.sh" "$T/repo" "$T/r2" "$PUSH" refs/heads/release > "$T/r2.txt" 2>&1; rc=$?
c "2 RELEASE_TAG that exists: refused (2), nothing made" '[ $rc = 2 ] && [ ! -e "$T/r2" ] && [ "$(git -C "$T/repo" rev-parse refs/heads/release)" = "$c1" ]'
old=$(git -C "$T/repo" log --format=%H refs/heads/site | while read -r s; do git -C "$T/repo" cat-file -e "$s:site/gate/regenerate.sh" 2>/dev/null || { echo "$s"; break; }; done)
git -C "$T/repo" update-ref refs/heads/site "$old"
env RELEASE_TAG=release-98 bash "$H/release.sh" "$T/repo" "$T/r3" "$PUSH" refs/heads/release > "$T/r3.txt" 2>&1; rc=$?
c "3 a site without regenerate.sh: stops (1), no commit, no tag, BRANCH_REF unchanged" '[ $rc = 1 ] && grep -q "no site/gate/regenerate.sh" "$T/r3.txt" && [ "$(git -C "$T/repo" rev-parse refs/heads/release)" = "$c1" ] && ! git -C "$T/repo" rev-parse -q --verify refs/tags/release-98 >/dev/null'
# 4-5: lib/lwrb in the clone, a commit on its tip (plumbing: the clone is bare); the site back at its tip
git -C "$T/repo" update-ref refs/heads/site "$(git -C "$1" rev-parse refs/heads/site)"
# the ledger commit: the branch's tip may carry page-like commits over it already (configs/, 2026-12-09)
L=lwrb; B=refs/heads/lib/$L; led=$(git -C "$T/repo" log --first-parent --format=%H -1 --grep='ledger: each record rebuilds identical at' $B)
onto() {   # PATH TEXT MESSAGE: a commit on lib/lwrb's tip with PATH's blob appended TEXT
    local blob tip; tip=$(git -C "$T/repo" rev-parse $B)
    blob=$( { git -C "$T/repo" show "$tip:$1"; printf '%s\n' "$2"; } | git -C "$T/repo" hash-object -w --stdin)
    GIT_INDEX_FILE=$T/ix git -C "$T/repo" read-tree "$tip" && GIT_INDEX_FILE=$T/ix git -C "$T/repo" update-index --cacheinfo "100644,$blob,$1" \
      && git -C "$T/repo" update-ref $B "$(git -C "$T/repo" commit-tree "$(GIT_INDEX_FILE=$T/ix git -C "$T/repo" write-tree)" -p "$tip" -m "$3")"
    rm -f "$T/ix"; }
onto libs/$L/rb/$L/page/meta.json "" "lib/$L: page text only (a test)"; pg=$(git -C "$T/repo" rev-parse $B)
bash "$H/release.sh" "$T/repo" "$T/r4" "$PUSH" refs/heads/release > "$T/r4.txt" 2>&1; rc=$?
c "4 a page-only commit over the ledger commit: released at the tip, named so" '[ $rc = 0 ] && grep -q "^lib $L ${pg:0:12} " "$T/r4/tree/RELEASE" && grep -q "page fragments only since its ledger commit ${led:0:12}" "$T/r4.txt" && [ "$(git -C "$T/repo" rev-parse refs/heads/release)" != "$c1" ] && git -C "$T/repo" rev-list --parents -1 refs/heads/release | grep -q "$pg"'
onto libs/$L/rb/$L/ledger.tsv "" "lib/$L: ledger.tsv touched (a test: not a page fragment nor a configuration directory)"
bash "$H/release.sh" "$T/repo" "$T/r5" "$PUSH" refs/heads/release > "$T/r5.txt" 2>&1; rc=$?
c "5 a commit outside page/ and configs/ on top: released at the ledger commit, not its tip" '[ $rc = 0 ] && grep -q "^lib $L ${led:0:12} " "$T/r5/tree/RELEASE" && grep -q "at its last passed check ${led:0:12}, not its tip" "$T/r5.txt"'
# 6: tag.sh refuses a tag without test_ground.sh among its tests (before any other check)
bash "$H/tag.sh" "$T/repo" refs/heads/tools tools-v0.0-test tools-v1.3.1 "$PUSH" -- bash "$H/test_release.sh" > "$T/t6.txt" 2>&1; rc=$?
c "6 tag.sh without test_ground.sh: refused (2), no tag" '[ $rc = 2 ] && grep -q "no test_ground.sh" "$T/t6.txt" && ! git -C "$T/repo" rev-parse -q --verify refs/tags/tools-v0.0-test >/dev/null'
echo "test_release: $ok of $n"; [ $ok = $n ]
