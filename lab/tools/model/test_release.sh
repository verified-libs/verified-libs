#!/bin/bash
# test_release.sh REPO: release.sh's steps of tools-v1.3.2, in a bare clone of REPO whose own identity is another one
# (REPO's refs are never touched; no build, no network):
#   1 a release with RELEASE_TAG: committed and tagged as the project; regenerate.sh ran and named what it changed;
#     a second regenerate.sh on the committed tree changes nothing (the gate's generated-same holds);
#   2 RELEASE_TAG that exists: refused (2) before anything is made;
#   3 a site part without site/gate/regenerate.sh: stops (1), nothing committed, no tag, BRANCH_REF unchanged.
# Run from a checkout of tools (its release.sh is the one tried).
H=$(cd "$(dirname "$0")" && pwd)
[ $# = 1 ] || { sed -n '2,8p' "$0"; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/test-release.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
git clone -q --bare "$1" "$T/repo" || exit 2
git -C "$T/repo" config user.name other; git -C "$T/repo" config user.email other@example.invalid
git -C "$T/repo" show refs/heads/lab:lab/model/pushable.txt > "$T/pushable.txt" || exit 2
P="verified-libs <contact@verified-libs.org>"
ok=0; n=0
c() { n=$((n+1)); if eval "$2"; then ok=$((ok+1)); echo "ok   $1"; else echo "FAIL $1"; fi; }
r0=$(git -C "$T/repo" rev-parse refs/heads/release)
env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL RELEASE_TAG=release-99 \
    bash "$H/release.sh" "$T/repo" "$T/r1" "$T/pushable.txt" refs/heads/release > "$T/r1.txt" 2>&1; rc=$?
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
env RELEASE_TAG=release-99 bash "$H/release.sh" "$T/repo" "$T/r2" "$T/pushable.txt" refs/heads/release > "$T/r2.txt" 2>&1; rc=$?
c "2 RELEASE_TAG that exists: refused (2), nothing made" '[ $rc = 2 ] && [ ! -e "$T/r2" ] && [ "$(git -C "$T/repo" rev-parse refs/heads/release)" = "$c1" ]'
old=$(git -C "$T/repo" log --format=%H refs/heads/site | while read -r s; do git -C "$T/repo" cat-file -e "$s:site/gate/regenerate.sh" 2>/dev/null || { echo "$s"; break; }; done)
git -C "$T/repo" update-ref refs/heads/site "$old"
env RELEASE_TAG=release-98 bash "$H/release.sh" "$T/repo" "$T/r3" "$T/pushable.txt" refs/heads/release > "$T/r3.txt" 2>&1; rc=$?
c "3 a site without regenerate.sh: stops (1), no commit, no tag, BRANCH_REF unchanged" '[ $rc = 1 ] && grep -q "no site/gate/regenerate.sh" "$T/r3.txt" && [ "$(git -C "$T/repo" rev-parse refs/heads/release)" = "$c1" ] && ! git -C "$T/repo" rev-parse -q --verify refs/tags/release-98 >/dev/null'
echo "test_release: $ok of $n"; [ $ok = $n ]
