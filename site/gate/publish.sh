#!/bin/bash
# Publish a release of the branch model (the reviewer's ruling, 2026-12-07: built as a dry run; the first real use is
# the owner's go at the switch). It pushes, in one atomic push and never forced:
#   - each branch RELEASE names (tools, site, each library, the archives) at the commit RELEASE names, not at its tip
#     (a later commit goes out with the release that names it), each a pushable branch of LAB's lab/model/pushable.txt;
#     the release branch at the release commit;
#   - main at the release commit (it descends from the public main, d88de5b, so main moves forward);
#   - the tag release-N at the release commit;
#   - gh-pages: one commit on top of the public gh-pages with the site the release gate built (its OUT/site), CNAME
#     and .nojekyll.
#   publish.sh --dry-run ARGS   everything, pushed into a stand-in public repository made here (PUBLIC_DIR, a bare
#                               repository in WORK whose main is d88de5b): nothing leaves this host
#   publish.sh --go release-N ARGS --public URL   the same into URL; only on the owner's word, every time
# ARGS: --repo REPO --release REV --gate-log FILE --gate-tree DIR --gate-out DIR --lab LAB --held FILE [--work DIR]
#   the release gate's run on this release: its log (every step of release-gate.sh "ok", "0 step(s) failed"), its tree
#   (its RELEASE must be the release commit's) and its OUT (the built site); LAB and the held branches as the gate's.
# Before anything is pushed: the gate's run must be a full pass of this release; the history step runs again
# (site/gate/history.py, on what is pushed: the release commit's history); every ref the public repository has must be an
# ancestor of what is pushed to it (no forced push, no + refspec, no --force anywhere); nothing is pushed if a step
# fails. --go needs the release's own tag name as its argument and an explicit --public: there is no default address.
# --name release-N: the release's name when the commit has no release-N tag yet (a candidate of site/gate/release-run.sh,
# whose tag is made only after the publication); a tag of that name elsewhere is refused.
# The commits it makes carry the project's name and address (GIT_NAME, GIT_EMAIL), not a person's.
set -euo pipefail
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
HERE=$(cd "$(dirname "$0")" && pwd)
mode=${1:-}; shift || true
GO_TAG=
case $mode in
    --dry-run) ;;
    --go) GO_TAG=${1:-}; shift || true; [[ $GO_TAG == release-* ]] || { echo "--go needs the release's tag name (release-N)"; exit 2; } ;;
    *) sed -n '2,22p' "$0"; exit 2 ;;
esac
REPO= REL= GLOG= GTREE= GOUT= LAB= HELD= WORK= PUBLIC= NAME=
while [ $# -gt 0 ]; do case $1 in
    --repo) REPO=$2;; --release) REL=$2;; --gate-log) GLOG=$2;; --gate-tree) GTREE=$2;; --gate-out) GOUT=$2;;
    --lab) LAB=$2;; --held) HELD=$2;; --work) WORK=$2;; --public) PUBLIC=$2;; --name) NAME=$2;;
    *) echo "unknown option $1"; exit 2;; esac; shift 2; done
for v in REPO REL GLOG GTREE GOUT LAB HELD; do [ -n "${!v}" ] || { echo "--${v,,} is needed"; exit 2; }; done
DOMAIN=${DOMAIN:-verified-libs.org}; GIT_NAME=${GIT_NAME:-verified-libs}; GIT_EMAIL=${GIT_EMAIL:-contact@verified-libs.org}
BASE=${PUBLIC_BASE:-d88de5b}   # the public main today; PRIVATE_HISTORY, MODEL_BASE as history.py's (for the tests)
commit=$(git -C "$REPO" rev-parse "$REL^{commit}"); c12=${commit:0:12}
[ -n "$WORK" ] || WORK=${TMPDIR:?}/publish-$(date -u +%Y%m%dT%H%M%SZ)-$c12
[ ! -e "$WORK" ] || { echo "$WORK exists"; exit 2; }
mkdir -p "$WORK"; echo "work: $WORK"

# 1. the gate's run: a full pass of this release
want=$(grep -oE '(^|then |else )step [a-z][a-z-]* ' "$HERE/release-gate.sh" | sed 's/.*step //' | sort -u | wc -l)
okn=$(grep -cE '^ok +[a-z-]+ ' "$GLOG" || true)
grep -qE '^0 step\(s\) failed; ' "$GLOG" || { echo "the gate's log has failures"; exit 1; }
[ "$okn" = "$want" ] || { echo "the gate's log has $okn steps ok, release-gate.sh has $want: not a full run"; exit 1; }
! grep -qE '^(FAIL|note) ' "$GLOG" || { echo "the gate's log has a FAIL or a step not run"; exit 1; }
cmp -s <(git -C "$REPO" show "$commit:RELEASE") "$GTREE/RELEASE" || { echo "the gate's tree is not this release's (RELEASE differs)"; exit 1; }
[ -s "$GOUT/site/index.html" ] || { echo "the gate's site ($GOUT/site) is missing"; exit 1; }
tag=$(git -C "$REPO" tag --points-at "$commit" -l 'release-*' | head -n 1)
if [ -n "$NAME" ]; then
    [[ $NAME == release-[0-9]* ]] || { echo "--name $NAME is not release-N"; exit 2; }
    t2=$(git -C "$REPO" rev-parse -q --verify "refs/tags/$NAME^{commit}" || true)
    [ -z "$t2" ] || [ "$t2" = "$commit" ] || { echo "a tag $NAME exists at another commit (${t2:0:12})"; exit 1; }
    [ -z "$tag" ] || [ "$tag" = "$NAME" ] || { echo "--name $NAME, but $c12 is tagged $tag"; exit 1; }
    tag=$NAME
fi
[ -n "$tag" ] || { echo "no release-N tag at $c12"; exit 1; }
[ -z "$GO_TAG" ] || [ "$GO_TAG" = "$tag" ] || { echo "--go $GO_TAG, but the release is $tag"; exit 2; }
echo "1 gate: a full pass of $tag ($c12), $okn steps"

# 2. the history again, on the branches as they are now
python3 -I "$HERE/history.py" "$REPO" "$LAB" "$HELD" --public "$BASE" --base "$BASE" --tip "$commit" --no-branches \
    --private "${PRIVATE_HISTORY:-bbfebf3}" --model-base "${MODEL_BASE:-bbfebf3}" > "$WORK/history.log" 2>&1 \
    || { tail -n 5 "$WORK/history.log"; echo "history refused: $WORK/history.log"; exit 1; }
echo "2 history: $(tail -n 1 "$WORK/history.log")"

# 3. the public repository: a stand-in for the dry run, the given address for --go
if [ "$mode" = --dry-run ]; then
    [ -z "$PUBLIC" ] || { echo "--public is for --go only; the dry run makes its own stand-in"; exit 2; }
    PUBLIC=$WORK/public-standin.git
    git init -q --bare "$PUBLIC"
    git -C "$REPO" push -q "$PUBLIC" "$(git -C "$REPO" rev-parse "$BASE^{commit}"):refs/heads/main"
    echo "3 stand-in: $PUBLIC (main at $BASE, no gh-pages)"
else
    [ -n "$PUBLIC" ] || { echo "--go needs --public: there is no default address"; exit 2; }
    echo "3 public: $PUBLIC"
fi
# what the public repository has, fetched into a work clone (never into REPO's refs)
W=$WORK/repo.git
git init -q --bare "$W"
git -C "$W" fetch -q "$REPO" "+refs/heads/*:refs/local/heads/*" "+refs/tags/release-*:refs/local/tags/release-*" \
    "+refs/work/rc/*:refs/local/rc/*" "+refs/proof/rc/*:refs/local/proof/*"   # a candidate of release-run.sh is on one of these
timeout 600 git -C "$W" fetch -q "$PUBLIC" "+refs/heads/*:refs/public/heads/*" "+refs/tags/*:refs/public/tags/*"

# 4. gh-pages: one commit on top of the public one, the gate's site, CNAME and .nojekyll
P=$WORK/pages; mkdir -p "$P"; cp -a "$GOUT/site/." "$P/"; echo "$DOMAIN" > "$P/CNAME"; : > "$P/.nojekyll"
export GIT_INDEX_FILE=$WORK/pages.index
git --git-dir="$W" --work-tree="$P" -C "$P" add -A .
ptree=$(git -C "$W" write-tree); unset GIT_INDEX_FILE
pparent=() old=
if old=$(git -C "$W" rev-parse -q --verify refs/public/heads/gh-pages); then pparent=(-p "$old"); fi
if [ -n "${old:-}" ] && [ "$(git -C "$W" rev-parse "$old^{tree}")" = "$ptree" ]; then
    pcommit=$old   # the public site is this site already: no new commit
else
    pcommit=$(GIT_AUTHOR_NAME=$GIT_NAME GIT_AUTHOR_EMAIL=$GIT_EMAIL GIT_COMMITTER_NAME=$GIT_NAME GIT_COMMITTER_EMAIL=$GIT_EMAIL \
        git -C "$W" commit-tree "$ptree" "${pparent[@]}" -m "Site built from $tag ($c12)")
fi
echo "4 gh-pages: $(git -C "$W" ls-tree -r --name-only "$pcommit" | wc -l) files, commit ${pcommit:0:12}${old:+ on ${old:0:12}}"

# 5. the refs, each moving forward only
specs=() bad=0
add() {   # NEW REF
    local new=$1 ref=$2 old
    if old=$(git -C "$W" rev-parse -q --verify "refs/public/${ref#refs/}"); then
        if [ "$old" = "$new" ]; then echo "   $ref: unchanged"; return; fi
        git -C "$W" merge-base --is-ancestor "$old" "$new" \
            || { echo "   $ref: ${old:0:12} is not an ancestor of ${new:0:12}: refused (no forced push)"; bad=1; return; }
        echo "   $ref: ${old:0:12} -> ${new:0:12}"
    else
        echo "   $ref: new at ${new:0:12}"
    fi
    specs+=("$new:$ref")
}
echo "5 refs:"
# each branch at the commit RELEASE names, not at its tip: what goes public is exactly what the gate saw; a later
# commit goes out with the release that names it (the reviewer's ruling, 2026-12-07)
pushable=$(grep -v '^#' "$LAB/lab/model/pushable.txt" | awk 'NF{print $1}')
while read -r kind a b _; do
    case $kind in tools) br=tools; c=$b;; site) br=site; c=$a;; lib) br=lib/$a; c=$b;; archive) br=archive/$a; c=$b;;
        *) echo "   RELEASE line '$kind $a': unknown"; bad=1; continue;; esac
    grep -qx -- "$br" <<<"$pushable" || { echo "   $br: in RELEASE, not a pushable branch: refused"; bad=1; continue; }
    full=$(git -C "$W" rev-parse -q --verify "$c^{commit}") || { echo "   $br: $c is no commit"; bad=1; continue; }
    git -C "$W" rev-parse -q --verify "refs/local/heads/$br" > /dev/null && git -C "$W" merge-base --is-ancestor "$full" "refs/local/heads/$br" \
        || { echo "   $br: ${full:0:12} is not on the branch: refused"; bad=1; continue; }
    git -C "$W" merge-base --is-ancestor "$full" "$commit" || { echo "   $br: ${full:0:12} is not in the release: refused"; bad=1; continue; }
    add "$full" "refs/heads/$br"
done < <(git -C "$W" show "$commit:RELEASE")
grep -qx release <<<"$pushable" && add "$commit" refs/heads/release
add "$commit" refs/heads/main
add "$commit" "refs/tags/$tag"
add "$pcommit" refs/heads/gh-pages
[ $bad = 0 ] || { echo "refused: nothing pushed"; exit 1; }
[ ${#specs[@]} -gt 0 ] || { echo "nothing to push"; exit 0; }
for s in "${specs[@]}"; do [[ $s != +* ]] || { echo "a forced refspec: refused"; exit 1; }; done

# 6. one atomic push, never forced; the dry run pushes into its stand-in
timeout 1200 git -C "$W" push -q --atomic "$PUBLIC" "${specs[@]}"
if [ "$mode" = --dry-run ]; then
    echo "6 dry run: ${#specs[@]} refs pushed into the stand-in $PUBLIC; nothing left this host"
    git -C "$PUBLIC" for-each-ref --format='   %(refname) %(objectname:short=12)' | head -n 80 > "$WORK/standin-refs.txt"
else
    echo "6 published $tag ($c12): ${#specs[@]} refs to $PUBLIC"
fi
