#!/bin/bash
# release-run.sh N [--tools TAG] [--again | --publish | --proof]: make release-N, one command (lab/RUNBOOK.md, "Release and publish").
#   (no option)  a new candidate: the previous release's tree (tag release-(N-1)) and built site; lab, the pushable list
#                and the held branches (LC_ALL=C); a pre-build in a bare clone; the public-tree list and lab's held-path
#                list from the trees and the commits (site/gate/ptc_list.py), scanned by the output lock and committed
#                on site and lab when they differ (pushed to the private remote by name); then the candidate: release.sh
#                (the newest tools tag's; the tools it takes are that tag's, or TAG's with --tools)
#                onto refs/work/rc/release-N/<attempt>, a copy of refs/heads/release, so
#                refs/heads/release and the tag stay as they are until the publication; the release gate (--previous:
#                the previous release's tree); publish.sh --dry-run; the visible-changes draft and the MCP field check
#                (site/gate/visible.py). Each attempt in WORK/a<k>/.
#   --again      after a change on lab only: the last attempt's candidate gated again (lab exported again, the gate,
#                the dry run, the draft); the earlier run kept in WORK/a<k>/again-<m>/.
#   --publish    on the publish word only: publish.sh --go of the last attempt (its gate and dry run must have passed);
#                then refs/heads/release and the tag release-N (annotated, as the project) at the candidate; the built
#                site kept as WORK/site (the next release's previous site); the live check (every built file fetched
#                from the domain equals the build, waiting up to 25 minutes for the deploy); the private push of
#                everything (lab/RUNBOOK.md, standing rule 4).
#   --proof      N already published: everything of a new candidate on a copy of release-(N-1), the lists compared
#                with the committed ones instead of committed, the dry run under a made-up name (release-999); nothing
#                is committed, tagged or pushed. For proving this script against a release made by hand.
# Runs itself under the host lock, capped (one heavy job at a time). Stops (exit 1) at the first failure, saying where.
# Environment: VL_REPO (~/vl-dev/newmodel), VL_RELEASES (~/vl-scratch/releases), VL_PUBLIC (the public address),
# VL_LOCK, VL_PREV_SITE (the previous built site, if not WORK of the previous release nor the public gh-pages).
set -u
N=${1:?usage: release-run.sh N [--tools TAG] [--again|--publish|--proof]}
if [ "${2:-}" = --tools ]; then export RELEASE_TOOLS=${3:?--tools TAG}; MODE=${4:-new}; else unset RELEASE_TOOLS; MODE=${2:-new}; fi
case $MODE in new|--again|--publish|--proof) ;; *) sed -n '2,25p' "$0"; exit 2 ;; esac
[[ $N =~ ^[0-9]+$ ]] || { echo "N is a number"; exit 2; }
REPO=${VL_REPO:-$HOME/vl-dev/newmodel}; BASE=${VL_RELEASES:-$HOME/vl-scratch/releases}
PUBLIC=${VL_PUBLIC:-git@github-verified-libs-public:verified-libs/verified-libs.git}; DOMAIN=${DOMAIN:-verified-libs.org}
LOCK=${VL_LOCK:-$HOME/vl-dev/host-build.lock}
REL=release-$N; PREV=release-$((N - 1)); W=$BASE/$REL; [ "$MODE" = --proof ] && W=$BASE/$REL-proof
HERE=$(cd "$(dirname "$0")" && pwd)
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1 TMPDIR=$W/tmp
mkdir -p "$TMPDIR"
if [ -z "${VL_LOCKED:-}" ]; then   # under the lock, capped; the same command again
    exec env VL_LOCKED=1 flock -w 3600 "$LOCK" systemd-run --user --scope -q -p MemoryMax=8G -p TasksMax=600 \
        choom -n 800 -- nice -n 19 timeout 10800 bash "$0" "$@"
fi
PROJ=(-c user.name=verified-libs -c user.email=contact@verified-libs.org)
g() { git -C "$REPO" "$@"; }
say() { echo "release-run: $*"; }
die() { echo "release-run: STOP: $*"; exit 1; }
t0=$SECONDS
# branches that are neither pushable nor held (old work names, not public and not held material)
NOT_HELD=(-e lwrb-v3.4.0 -e newmodel -e 'release-dry.*' -e proto/rust-crates -e work/indep)

lab_export() {   # LAB as the gate reads it: refs/heads/lab now
    rm -rf "$W/lab"; mkdir -p "$W/lab"; g archive refs/heads/lab | tar -x -C "$W/lab" || die "lab export"
    say "lab $(g rev-parse --short=12 refs/heads/lab)"
}
gate_dry_visible() {   # $1: the attempt's directory, $2: the candidate commit
    local A=$1 C=$2 name=$REL
    [ "$MODE" = --proof ] && name=release-999
    timeout 3600 bash "$A/build/tree/site/gate/release-gate.sh" "$A/build/tree" "$A/out" --lab "$W/lab" --repo "$REPO" \
        --commit "$C" --held-branches "$W/held" --contract-same-as bbfebf3 --previous "$W/prev/tree" > "$A/gate.txt" 2>&1
    local rc=$?
    grep -v '^note' "$A/gate.txt" | tail -n 30
    [ $rc = 0 ] || die "the gate failed (exit $rc): $A/gate.txt"
    timeout 1800 bash "$HERE/publish.sh" --dry-run --name "$name" --repo "$REPO" --release "$C" --gate-log "$A/gate.txt" \
        --gate-tree "$A/build/tree" --gate-out "$A/out" --lab "$W/lab" --held "$W/held" --work "$A/publish-dry" \
        > "$A/publish-dry.txt" 2>&1 || { tail -n 5 "$A/publish-dry.txt"; die "the dry run failed: $A/publish-dry.txt"; }
    grep -v -E '^   refs/heads/lib/' "$A/publish-dry.txt" | tail -n 14
    python3 -I "$HERE/visible.py" "$W/prev/site" "$A/out/site" "$A/visible" "$REL" || die "visible.py"
    say "the draft: $A/visible/VISIBLE-CHANGES.md"
}
last_attempt() { ls -d "$W"/a[0-9]* 2>/dev/null | sed 's|.*/a||' | sort -n | tail -n 1; }

# --- --again: the last attempt gated again after a change on lab ---
if [ "$MODE" = --again ]; then
    k=$(last_attempt); [ -n "$k" ] || die "no attempt in $W"
    A=$W/a$k; C=$(cat "$A/commit"); m=1; while [ -e "$A/again-$m" ]; do m=$((m + 1)); done
    mkdir -p "$A/again-$m"; for x in out gate.txt publish-dry publish-dry.txt visible; do [ ! -e "$A/$x" ] || mv "$A/$x" "$A/again-$m/"; done
    lab_export
    gate_dry_visible "$A" "$C"
    say "candidate ${C:0:12} (refs/work/rc/$REL/$k) gated again; $((SECONDS - t0)) s. Report, then wait for the publish word."
    exit 0
fi

# --- --publish: on the publish word only ---
if [ "$MODE" = --publish ]; then
    k=$(last_attempt); [ -n "$k" ] || die "no attempt in $W"
    A=$W/a$k; C=$(cat "$A/commit")
    grep -qE '^0 step\(s\) failed' "$A/gate.txt" || die "the last attempt's gate did not pass"
    grep -q '^6 dry run' "$A/publish-dry.txt" || die "the last attempt's dry run did not pass"
    [ "$(g rev-parse refs/work/rc/$REL/$k)" = "$C" ] || die "refs/work/rc/$REL/$k is not the candidate"
    old=$(g rev-parse "$PREV^{commit}"); [ "$(g rev-parse refs/heads/release)" = "$old" ] || die "refs/heads/release is not $PREV"
    timeout 1800 bash "$HERE/publish.sh" --go "$REL" --name "$REL" --repo "$REPO" --release "$C" --gate-log "$A/gate.txt" \
        --gate-tree "$A/build/tree" --gate-out "$A/out" --lab "$W/lab" --held "$W/held" --work "$A/publish-go" \
        --public "$PUBLIC" > "$A/publish-go.txt" 2>&1 || { tail -n 5 "$A/publish-go.txt"; die "publish.sh --go failed: $A/publish-go.txt"; }
    grep -v -E '^   refs/heads/lib/' "$A/publish-go.txt" | tail -n 14
    tools=$(awk '$1=="tools"{print $2}' "$A/build/tree/RELEASE"); nl=$(grep -c '^lib ' "$A/build/tree/RELEASE")
    g update-ref refs/heads/release "$C" "$old" || die "refs/heads/release not set"
    g "${PROJ[@]}" tag -a "$REL" "$C" -m "$REL: $tools, $nl libraries (RELEASE names each commit)" || die "the tag $REL not made"
    say "refs/heads/release and the tag $REL at ${C:0:12}"
    rm -rf "$W/site"; cp -a "$A/out/site" "$W/site"
    # the live check: wait for the deploy until every file that changed against the previous built site is live as
    # built (one unchanged file, e.g. index.html, says nothing about the deploy), then every built file
    changed=$(cd "$A/out/site" && find . -type f | sed 's|^\./||' | sort | while IFS= read -r f; do
        cmp -s "$f" "$W/prev/site/$f" || echo "$f"; done)
    ok=0
    for i in $(seq 1 50); do
        ok=1
        while IFS= read -r f; do
            [ -z "$f" ] && continue
            curl -s -A 'Mozilla/5.0 (site check)' "https://$DOMAIN/$f?r=${C:0:12}-$i" | cmp -s - "$A/out/site/$f" || { ok=0; break; }
        done <<< "$changed"
        [ $ok = 1 ] && break
        sleep 30
    done
    [ $ok = 1 ] || die "the live site does not show $REL after 25 minutes; nothing else done"
    live_same() { curl -s -A 'Mozilla/5.0 (site check)' "https://$DOMAIN/$1?r=${C:0:12}$2" | cmp -s - "$A/out/site/$1"; }
    bad=0; n=0
    while IFS= read -r f; do
        n=$((n + 1)); live_same "$f" "" && continue
        sleep 10; live_same "$f" "-again" && { echo "live: $f at the second fetch"; continue; }   # one failed fetch says nothing of the site
        echo "live differs: $f"; bad=$((bad + 1))
    done < <(cd "$A/out/site" && find . -type f | sed 's|^\./||' | sort)
    [ $bad = 0 ] || die "$bad of $n live files differ from the build"
    say "live: $n of $n files equal the build"
    g push private 'refs/heads/*:refs/heads/*' '^refs/heads/lwrb-v3.4.0' 'refs/tags/*:refs/tags/*' 'refs/work/*:refs/work/*' \
        'refs/measure/*:refs/measure/*' 2>&1 | tail -n 6 || die "the private push"
    say "$REL published and verified; $((SECONDS - t0)) s"
    exit 0
fi

# --- a new candidate (or --proof) ---
g rev-parse -q --verify "refs/tags/$PREV^{commit}" > /dev/null || die "$PREV is no tag"
if [ "$MODE" = --proof ]; then g rev-parse -q --verify "refs/tags/$REL" > /dev/null || die "--proof is for a published $REL"
else ! g rev-parse -q --verify "refs/tags/$REL" > /dev/null || die "$REL exists"
     [ "$(g rev-parse refs/heads/release)" = "$(g rev-parse "$PREV^{commit}")" ] || die "refs/heads/release is not $PREV"; fi
# 1. the previous release: its tree and its built site
if [ ! -d "$W/prev/tree" ]; then mkdir -p "$W/prev/tree"; g archive "$PREV" | tar -x -C "$W/prev/tree" || die "export of $PREV"; fi
if [ ! -d "$W/prev/site" ]; then
    if [ -n "${VL_PREV_SITE:-}" ]; then cp -a "$VL_PREV_SITE" "$W/prev/site"
    elif [ -d "$BASE/$PREV/site" ]; then cp -a "$BASE/$PREV/site" "$W/prev/site"
    else   # the public gh-pages, which is the previous release's built site until this release is published
        rm -rf "$W/prev/gh.git"; git init -q --bare "$W/prev/gh.git"
        git -C "$W/prev/gh.git" fetch -q "$PUBLIC" refs/heads/gh-pages:refs/heads/gh-pages || die "fetch of the public gh-pages"
        mkdir -p "$W/prev/site"; git -C "$W/prev/gh.git" archive gh-pages | tar -x -C "$W/prev/site"
        rm -f "$W/prev/site/CNAME" "$W/prev/site/.nojekyll"
    fi
fi
say "previous: $PREV $(g rev-parse --short=12 "$PREV^{commit}")"
# 2. lab, the pushable list, the held branches
lab_export
cp "$W/lab/lab/model/pushable.txt" "$W/pushable.txt"; grep -v '^#' "$W/pushable.txt" | sed '/^$/d' | sort -u > "$W/pushable"
g for-each-ref --format='%(refname:short)' refs/heads | sort -u | comm -23 - "$W/pushable" | grep -vx "${NOT_HELD[@]}" > "$W/held" || true
if [ -f "$BASE/$PREV/held" ]; then cmp -s "$W/held" "$BASE/$PREV/held" && say "held branches: $(wc -l < "$W/held"), as at $PREV" \
    || say "held branches: $(wc -l < "$W/held"), $(diff "$BASE/$PREV/held" "$W/held" | grep -c '^>') new and $(diff "$BASE/$PREV/held" "$W/held" | grep -c '^<') gone since $PREV (names in $W/held, never printed)"
else say "held branches: $(wc -l < "$W/held")"; fi
tag=$(g tag -l 'tools-v*' --sort=-v:refname | head -n 1); g show "$tag:lab/tools/model/release.sh" > "$W/release.sh" || die "release.sh of $tag"
[ -z "${RELEASE_TOOLS:-}" ] || grep -q RELEASE_TOOLS "$W/release.sh" || die "$tag's release.sh does not know --tools"
# 3. the pre-build, in a bare clone (the real repository untouched)
rm -rf "$W/pre.git" "$W/pre"; git clone -q --bare "$REPO" "$W/pre.git" || die "the bare clone"
bash "$W/release.sh" "$W/pre.git" "$W/pre" "$W/pushable.txt" refs/heads/release > "$W/pre.txt" 2>&1 || { tail -n 5 "$W/pre.txt"; die "the pre-build: $W/pre.txt"; }
say "pre-build: $(tail -n 1 "$W/pre.txt" | cut -c1-160)"
# 4. the public-tree list and lab's held-path list
mkdir -p "$W/lists"
python3 -I "$HERE/ptc_list.py" "$REPO" "$W/prev/tree" "$W/pre/tree" "$W/lab" "$N" "$W/lists/site.tsv" "$W/lists/lab.tsv" || die "the public-tree list"
rm -rf "$W/lists/scan"; mkdir -p "$W/lists/scan/site/gate"; cp "$W/lists/site.tsv" "$W/lists/scan/site/gate/public-tree-changes.tsv"
python3 -I "$W/lab/lab/tools/output-lock.py" "$W/lists/scan" > "$W/lists/scan.txt" 2>&1
grep -q ' 0 hits' "$W/lists/scan.txt" || { cat "$W/lists/scan.txt"; die "the output lock hit the list"; }
commit_file() {   # BRANCH PATH FILE MESSAGE: one file onto a branch, as the project, the old tip checked
    local br=$1 p=$2 f=$3 msg=$4 ix=$W/lists/ix c t old
    old=$(g rev-parse "refs/heads/$br"); rm -f "$ix"
    GIT_INDEX_FILE=$ix g read-tree "$old"; GIT_INDEX_FILE=$ix g update-index --add --cacheinfo "100644,$(g hash-object -w "$f"),$p"
    t=$(GIT_INDEX_FILE=$ix g write-tree); rm -f "$ix"
    c=$(g "${PROJ[@]}" commit-tree "$t" -p "$old" -m "$msg") && g update-ref "refs/heads/$br" "$c" "$old" || die "commit on $br"
    g push -q private "refs/heads/$br:refs/heads/$br" || die "push of $br to the private remote"
    say "$br: ${c:0:12} ($p)"
}
nrows=$(grep -vc '^#' "$W/lists/site.tsv")
if [ "$MODE" = --proof ]; then
    diff <(grep -v '^#' "$W/lists/site.tsv" | cut -f1,2 | sort) <(grep -v '^#' "$W/pre/tree/site/gate/public-tree-changes.tsv" | cut -f1,2 | sort) \
        > "$W/lists/proof.diff" && say "the list: the same rows (path, kind) as the committed one ($nrows)" || say "the list differs from the committed one: $W/lists/proof.diff"
else
    g show "refs/heads/site:site/gate/public-tree-changes.tsv" | cmp -s - "$W/lists/site.tsv" \
        || commit_file site site/gate/public-tree-changes.tsv "$W/lists/site.tsv" "The public-tree list for $REL against $PREV ($nrows rows; site/gate/ptc_list.py)"
    g show "refs/heads/lab:lab/held/public-tree-changes.tsv" | cmp -s - "$W/lists/lab.tsv" \
        || { commit_file lab lab/held/public-tree-changes.tsv "$W/lists/lab.tsv" "lab/held/public-tree-changes.tsv for $REL against $PREV (site/gate/ptc_list.py)"; lab_export; }
fi
# 5. the candidate on a work ref
RC=refs/work/rc/$REL; base=refs/heads/release
[ "$MODE" = --proof ] && { RC=refs/proof/rc/$REL; base="$PREV^{commit}"; }   # a proof's candidate is never pushed
k=1; while g rev-parse -q --verify "$RC/$k" > /dev/null || [ -e "$W/a$k" ]; do k=$((k + 1)); done
A=$W/a$k; mkdir -p "$A"
g update-ref "$RC/$k" "$(g rev-parse "$base")" || die "$RC/$k"
bash "$W/release.sh" "$REPO" "$A/build" "$W/pushable.txt" "$RC/$k" > "$A/build.txt" 2>&1 || { tail -n 5 "$A/build.txt"; die "release.sh: $A/build.txt"; }
C=$(g rev-parse "$RC/$k"); echo "$C" > "$A/commit"
say "candidate ${C:0:12} at $RC/$k: $(head -n 2 "$A/build/tree/RELEASE" | tr '\n' ' ')"
[ "$MODE" = --proof ] || cmp -s <(tail -n +3 "$W/pre/tree/RELEASE") <(tail -n +3 "$A/build/tree/RELEASE") || say "note: RELEASE's libraries differ from the pre-build's"
# 6. the gate, the dry run, the draft
gate_dry_visible "$A" "$C"
say "candidate ${C:0:12}; $((SECONDS - t0)) s. Report the gate log, the dry-run log and the draft; wait for the publish word."
