#!/bin/bash
# test_skeleton.sh REPO: the template kind's chain at every tools tag (the owner's yes of 2026-12-20, through the
# reviewer: "one runner ... so it never goes stale"), through update.sh's two paths (tools-v1.21.30): a new library's
# first measurement (update.sh add) and its update to a new pin (update.sh update). The parts lie on the private branch
# kind-skeleton of REPO (tools-part/: kinds/skel and lab/tools/model/skel-*; lib-part/: the stand-in library skel-lib's
# facts for the library starter and its hand part, a new library's starting state; site-part/: the pages';
# update-pin.tsv: the stand-in's second commit);
# nothing of them reaches a published tree. In a mirror clone of REPO whose "private" remote is a scratch copy of it
# (origin's push URL /dev/null), with the project's identity:
#   1 the tools = the tools ref with tools-part laid in, tagged in the clone as the newest tools tag with ".1" (the
#     trees' RELEASE names a tag); lib/skel-lib = that commit with the starter's unit (starter.py, from
#     lib-part/starter-input.tsv) and lib-part's hand files over it; the clone's lab with its own host lock
#     file (tag.sh holds the real one while this runs)
#     and its site and library branches at the commits of the newest release (its RELEASE), which fit each other: a
#     library or a page that has changed since does not stop a tools tag. The library branches' own tips are read by
#     tag.sh's join, linescan.py and refscan.py, and built by each library's roll
#   2 update.sh add skel-lib PIN1, every stage: the measuring tree, the host stage (carry: no stored record, counted as
#     DIFFERS by kinds.py first; the slot program; independence), the plan, kind-boards.sh with the board script as it
#     is and the stand-in runner (bench/run-standin.py, VL_SKEL_RUNNER: no board, no probe; its runs dated
#     2000-01-01), place (dated), the writers, the roll (the check: every record MATCH), the lab stage (the branch
#     pushable, its unit shown); then add again is refused (the library has stored records)
#   3 update.sh update skel-lib PIN2 (update-pin.tsv; the runs dated 2000-01-02), every stage: the pin moved, carry
#     DIFFERS against the stored records, the boards, the new dated records beside the first, the writers, the roll
#   3b the same pin with a changed note alone, to the writers: no image differs, the note is in use.json, nothing else
#   4 the pages' part on the results the writers just wrote: site-part/lay.sh on a tree joined after the update, then
#     site/gate/release-gate.sh --only join-pages,contract,generators,page-build,mcp-tests,site-tests
# The made-up URL of the stand-in is served by the library mirror (git's url.<mirror>.insteadOf, this run only). No
# board write (the stand-in counts its "writes": one per board, as planned). The work directory goes after a pass and
# stays after a failure (named). Runs under tag.sh's host lock: it takes none itself (run it alone under
# `flock "$VL_HOST_LOCK"`). Prints ok/FAIL lines and "test_skeleton: N cases not as expected"; exit 1 when one is, 2
# when a step could not run.
set -u
export LC_ALL=C
[ $# = 1 ] || { sed -n '2,28p' "$0" >&2; exit 2; }
SRC=$(cd "$1" && pwd)
SK=refs/heads/kind-skeleton
fails=0
ok() { echo "ok   $*"; }
bad() { echo "FAIL $*"; fails=$((fails + 1)); }
die() { echo "test_skeleton: $*"; echo "test_skeleton: could not run"; exit 2; }
end() { echo "test_skeleton: $fails cases not as expected"; echo "  (work kept: $W)"; exit 1; }
git -C "$SRC" rev-parse -q --verify "$SK" >/dev/null || die "no $SK in $SRC"
W=$(mktemp -d "${TMPDIR:-/tmp}/skel.XXXXXX") || exit 2
echo "test_skeleton: work $W"
R=$W/repo.git
P=(-c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null)
git clone -q --mirror --local "$SRC" "$R" || die "clone"
git -C "$R" remote set-url --push origin /dev/null/no-push && git -C "$R" config remote.origin.mirror false
git -C "$R" config user.name verified-libs && git -C "$R" config user.email contact@verified-libs.org
git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
RT=$(git -C "$R" tag -l 'release-*' --sort=-v:refname | head -n 1); git -C "$R" show "refs/tags/$RT:RELEASE" > "$W/RELEASE" || die "no release with its RELEASE"
while read -r k n c _; do   # "site <commit>", "lib <name> <commit> <tag>", "archive <name> <commit>"
    case $k in site) b=site c=$n ;; lib|archive) b=$k/$n ;; *) continue ;; esac
    c=$(git -C "$R" rev-parse -q --verify "$c^{commit}") && git -C "$R" update-ref "refs/heads/$b" "$c" || die "$RT's $b"
done < "$W/RELEASE"
mkdir -p "$W/sk" && git -C "$R" archive "$SK" | tar -x -C "$W/sk" || die "the parts"

# 1 the tools with tools-part; lib/skel-lib; the clone's lab; its "private" remote
git -C "$R" worktree add -q --detach "$W/tw" refs/heads/tools || die "tools worktree"
cp -a "$W/sk/tools-part/." "$W/tw/" && git -C "$W/tw" add -A && git -C "$W/tw" "${P[@]}" commit -q -m "the template kind's tools part" || die "tools commit"
TC=$(git -C "$W/tw" rev-parse HEAD); git -C "$R" update-ref refs/heads/tools "$TC"
TN=$(git -C "$R" describe --tags --abbrev=0 --match 'tools-v*' "$TC^") || die "no tools tag"; TN=$TN.1
git -C "$R" tag "$TN" "$TC" || die "the clone's tools tag $TN"
# (tools-v1.21.32) the stand-in's unit as a new library's starts: the starter's (starter.py, kinds/skel/starter.tsv, its
# facts in lib-part/starter-input.tsv), then the hand part over it (lib-part/libs: the adapter's body, the use rows),
# each hand file one the starter laid
python3 -I "$W/tw/lab/tools/model/starter.py" "$W/tw" skel "$W/sk/lib-part/starter-input.tsv" "$W/tw" > "$W/starter.log" 2>&1 \
    || die "the starter ($W/starter.log)"
( cd "$W/sk/lib-part" && find libs -type f ) | while read -r f; do [ -f "$W/tw/$f" ] || echo "$f"; done > "$W/hand-not-laid.txt"
[ -s "$W/hand-not-laid.txt" ] && die "lib-part's hand files the starter did not lay ($W/hand-not-laid.txt)"
cp -a "$W/sk/lib-part/libs/." "$W/tw/libs/" && git -C "$W/tw" add -A && git -C "$W/tw" "${P[@]}" commit -q -m "skel-lib: its part" || die "lib commit"
git -C "$R" update-ref refs/heads/lib/skel-lib "$(git -C "$W/tw" rev-parse HEAD)"
git -C "$R" worktree add -q --detach "$W/lab" refs/heads/lab || die "lab worktree"
echo "export VL_HOST_LOCK=$W/host.lock   # the clone's own (test_skeleton.sh)" >> "$W/lab/lab/model/host-env.sh"
awk '$1 == "lib" || $1 == "archive" {print $1 "/" $2}' "$W/RELEASE" > "$W/lab/lab/model/pushable.txt"
git -C "$W/lab" "${P[@]}" commit -q -am "the clone: its own host lock, the release's branches" || die "lab commit"
git -C "$R" update-ref refs/heads/lab "$(git -C "$W/lab" rev-parse HEAD)"
git -C "$R" worktree remove --force "$W/lab" || die "lab worktree"
git clone -q --bare --local "$R" "$W/private.git" && git -C "$R" remote add private "$W/private.git" || die "the clone's private remote"
ok "the parts laid in a clone whose private remote is a scratch copy: tools ${TC:0:12} ($TN), the site and $(grep -c '^lib ' "$W/RELEASE") libraries of $RT, lib/skel-lib from the starter ($(grep -c '^laid: ' "$W/starter.log") files) and the hand part"
TL=$W/tw/lab/tools/model
PIN1=$(awk -F'\t' '$1 == "pin" {print $2}' "$W/sk/lib-part/starter-input.tsv")
read -r _ PIN2 V2 V1 < <(grep -v '^#' "$W/sk/update-pin.tsv")
[ ${#PIN1} = 40 ] && [ ${#PIN2} = 40 ] || die "the stand-in's pins ('$PIN1', '$PIN2')"
MIR=$(ls -d "${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}"/*-skel-lib.git 2>/dev/null | head -n 1)
[ -n "$MIR" ] && git -C "$MIR" cat-file -e "$PIN1^{commit}" && git -C "$MIR" cat-file -e "$PIN2^{commit}" || die "the library mirror lacks skel-lib's two commits"
mkdir -p "$W/libs0"
UE=(env VL_REPO="$R" VL_UPDATE_DIR="$W/u" VL_ROLL_DIR="$W/rolls" VL_SKEL_LIBS_FROM="$W/libs0" VL_SKEL_RUNNER=run-standin.py
    GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0="url.file://$MIR.insteadOf" GIT_CONFIG_VALUE_0=https://example.invalid/skel-lib.git)
U=$W/u/skel-lib
options() {   # the stand-in's option registers, as kind-boards.sh reads them
    for p in nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20; do
        mkdir -p "$U/k-skel/boards/${p%:*}/log"
        printf '{"schema": "board-options/1", "board": "%s", "time": "2000-01-01T00:00:00Z", "regions": [{"name": "stand-in", "words": ["0x00000000"]}]}\n' \
            "${p#*:}" > "$U/k-skel/boards/${p%:*}/log/options.json"
    done
}
records() { git -C "$R" ls-tree -r --name-only refs/heads/lib/skel-lib -- libs/skel-lib | grep -c "/configs/skel-sum/$1"; }

# 2 update.sh add
options
"${UE[@]}" VL_STANDIN_DATE=2000-01-01 bash "$TL/update.sh" add skel-lib "$PIN1" > "$W/add.log" 2>&1; rc=$?
[ $rc = 0 ] && grep -q '^added: lib/skel-lib' "$W/add.log" && ok "update.sh add: every stage, pin to lab" \
    || { bad "update.sh add: exit $rc ($(grep -E 'STOP|update:' "$W/add.log" | tail -n 1 | cut -c1-160))"; end; }
[ "$(grep -c ': no stored record, .* (a first measurement): DIFFERS$' "$U/host/skel-first.txt")" = 6 ] \
    && ok "add's carry: no stored record, counted as DIFFERS on six boards (kinds.py first)" || bad "add's carry ($U/host/skel-first.txt)"
[ "$(awk '{s += $3} END {print s}' "$U/kinds-plan.txt")" = 6 ] && ok "add's plan: one bundle per board, 6 writes" || bad "add's plan: $(paste -sd'|' "$U/kinds-plan.txt")"
grep -q 'the kinds. boards: done (6 boards)' "$U/update.log" && ok "add's boards: kind-boards.sh, six boards done with the stand-in runner" || bad "add's boards ($U/update.log)"
[ "$(records 'records/skel-2000-01-01/[a-z0-9]*\.json$')" = 6 ] && ok "add's place: six dated records (configs/skel-sum/records/skel-2000-01-01/)" \
    || bad "add's place: $(records 'records/skel-2000-01-01/') files"
[ "$(records 'results/.*-2000-01-01\.json$')" = 12 ] && [ "$(records 'use\.json$')" = 1 ] && ok "add's writers: use.json and 12 results (cycles and size on six boards)" \
    || bad "add's writers: $(records 'results/') results"
git -C "$R" show "refs/heads/lib/skel-lib:libs/skel-lib/skel/skel-lib/configs/skel-sum/results/cycles-nrf5340dk-none-1c-2000-01-01.json" | python3 -I -c '
import json, sys
r = json.load(sys.stdin)
assert r["source"][0].startswith("libs/skel-lib/skel/skel-lib/configs/skel-sum/records/skel-2000-01-01/"), r["source"]
assert r["tools"] and r["source_branch"] == ["the configuration'"'"'s library branch"], (r["tools"], r["source_branch"])
assert set(r["values"]) == {"on", "off"} and "sum" in r["values"]["on"] and r["run"]["board"], r
' && ok "a result names its dated record, the tools tag, the library's branch and its run" || bad "a result's fields"
grep -qE '^check lib/skel-lib: 6 of 6 MATCH' "$U/roll/summary.txt" 2>/dev/null && ok "add's roll: the check, 6 of 6 MATCH" \
    || bad "add's roll: $(tail -n 1 "$U/roll/summary.txt" 2>/dev/null | cut -c1-120)"
git -C "$R" show refs/heads/lab:lab/model/pushable.txt | grep -qx lib/skel-lib && \
    git -C "$R" show refs/heads/lab:units/status.tsv | grep -qP '^skel/skel-lib\tskel\thttps://example.invalid/skel-lib.git\tadapter_skel_sum\tshown\t' && \
    [ "$(git -C "$W/private.git" rev-parse refs/heads/lab refs/heads/lib/skel-lib)" = "$(git -C "$R" rev-parse refs/heads/lab refs/heads/lib/skel-lib)" ] \
    && ok "add's lab stage: the branch pushable, its unit shown, both pushed by name" || bad "add's lab stage"
"${UE[@]}" bash "$TL/update.sh" abandon skel-lib > "$W/abandon1.log" 2>&1 || die "abandon after add ($W/abandon1.log)"
"${UE[@]}" bash "$TL/update.sh" add skel-lib "$PIN1" > "$W/add2.log" 2>&1; rc=$?
[ $rc = 2 ] && grep -q 'add: skel-lib has stored records or results' "$W/add2.log" && ok "add again: refused, the library has stored records" \
    || bad "add again: exit $rc ($(tail -n 1 "$W/add2.log" | cut -c1-120))"
"${UE[@]}" bash "$TL/update.sh" abandon skel-lib > "$W/abandon2.log" 2>&1 || die "abandon after add again ($W/abandon2.log)"

# 3 update.sh update to the stand-in's second commit
options
"${UE[@]}" VL_STANDIN_DATE=2000-01-02 bash "$TL/update.sh" update skel-lib "$PIN2" --version "$V2" --old-version "$V1" > "$W/update.log" 2>&1; rc=$?
[ $rc = 0 ] && grep -q '^updated: lib/skel-lib' "$W/update.log" && ok "update.sh update to ${PIN2:0:8}: every stage, pin to roll" \
    || { bad "update.sh update: exit $rc ($(grep -E 'STOP|update:' "$W/update.log" | tail -n 1 | cut -c1-160))"; end; }
grep -q "$PIN2" <(git -C "$R" show "refs/heads/lib/skel-lib:libs/skel-lib/skel/skel-lib/frag/kinds/skel/libs.lock") && ok "update's pin: the lock line at ${PIN2:0:8}" || bad "update's pin"
[ "$(grep -c ' DIFFERS$' "$U/host/skel-carry.txt")" = 6 ] && ! grep -q 'no stored record' "$U/host/skel-carry.txt" \
    && ok "update's carry: the stored records, six DIFFERS" || bad "update's carry ($U/host/skel-carry.txt)"
[ "$(records 'records/skel-2000-01-02/[a-z0-9]*\.json$')" = 6 ] && [ "$(records 'records/skel-2000-01-01/[a-z0-9]*\.json$')" = 6 ] \
    && ok "update's place: six new dated records beside the first six" || bad "update's place: $(records 'records/skel-2000-01-02/') new files"
[ "$(records 'results/.*-2000-01-02\.json$')" = 12 ] && ok "update's writers: 12 new results" || bad "update's writers: $(records 'results/.*-2000-01-02') new results"
grep -qE '^check lib/skel-lib: 6 of 12 MATCH, 6 stay at their earlier tag' "$U/roll/summary.txt" 2>/dev/null \
    && ok "update's roll: the check, the new 6 MATCH, the first 6 stay at their earlier tag (a record keeps its tools version)" \
    || bad "update's roll: $(tail -n 1 "$U/roll/summary.txt" 2>/dev/null | cut -c1-120)"

# 3b a changed note alone, at the same pin: no image differs, no board, and the writers stage has it in use.json; the branch goes back after it
"${UE[@]}" bash "$TL/update.sh" abandon skel-lib > "$W/abandon3.log" 2>&1 || die "abandon after update ($W/abandon3.log)"
L0=$(git -C "$R" rev-parse refs/heads/lib/skel-lib)
git -C "$W/tw" checkout -q --detach "$L0" && printf 'adapter_skel_sum\tnote\tA note of the test.\ttest_skeleton.sh\n' >> "$W/tw/libs/skel-lib/skel/skel-lib/use-read.tsv" \
    && git -C "$W/tw" "${P[@]}" commit -q -am "skel-lib: a note" && git -C "$R" update-ref refs/heads/lib/skel-lib "$(git -C "$W/tw" rev-parse HEAD)" "$L0" || die "the note's commit"
git -C "$W/tw" checkout -q --detach "$TC" || die "the tools worktree back"
"${UE[@]}" bash "$TL/update.sh" update skel-lib "$PIN2" --to writers --max-writes 0 > "$W/note.log" 2>&1; rc=$?
[ $rc = 0 ] && [ ! -s "$U/host/kinds-differ.txt" ] && git -C "$R" show refs/work/update/skel-lib:libs/skel-lib/skel/skel-lib/configs/skel-sum/use.json | grep -q 'A note of the test' \
    && [ "$(cat "$U/writers-taken.txt")" = "changed libs/skel-lib/skel/skel-lib/configs/skel-sum/use.json" ] && ok "a changed note, no image: the writers stage has it in use.json, nothing else" \
    || bad "a changed note, no image: exit $rc ($(tail -n 1 "$W/note.log" | cut -c1-160); $U/writers-taken.txt)"
"${UE[@]}" bash "$TL/update.sh" abandon skel-lib > "$W/abandon4.log" 2>&1 || die "abandon after the note ($W/abandon4.log)"
git -C "$R" update-ref refs/heads/lib/skel-lib "$L0" || die "the branch back"

# 4 the pages, on the results the writers just wrote
git -C "$R" show refs/heads/lab:lab/model/pushable.txt > "$W/pushable.txt"
git -C "$R" worktree add -q --detach "$W/lab" refs/heads/lab || die "lab worktree"
TREE_ONLY=1 TIPS=1 TOOLS_REF="$TN" bash "$TL/release.sh" "$R" "$W/ptree" "$W/pushable.txt" refs/scratch/unused \
    > "$W/ptree.log" 2>&1 || die "the pages' tree ($W/ptree.log)"
C=$W/ptree/tree
bash "$W/sk/site-part/lay.sh" "$C" > "$W/lay.log" 2>&1 || bad "site-part/lay.sh ($W/lay.log)"
(cd "$C" && bash site/gate/release-gate.sh "$C" "$W/gate" --lab "$W/lab" --only join-pages,contract,generators,page-build,mcp-tests,site-tests) \
    > "$W/gate.log" 2>&1 && ok "the pages' part on these results: the gate's steps pass" || bad "the pages' gate steps ($W/gate.log: $(grep -m1 FAIL "$W/gate.log" | cut -c1-100))"
echo "test_skeleton: $fails cases not as expected"
[ "$fails" = 0 ] || { echo "  (work kept: $W)"; exit 1; }
rm -rf "${W:?}"
exit 0
