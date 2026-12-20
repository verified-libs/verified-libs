#!/bin/bash
# test_skeleton.sh REPO: the template kind's chain at every tools tag (the owner's yes of 2026-12-20, through the
# reviewer: "one runner ... so it never goes stale"). The parts lie on the private branch kind-skeleton of REPO
# (tools-part/: kinds/skel and lab/tools/model/skel-*; lib-part/: the stand-in library skel-lib's branch part;
# site-part/: the pages'); nothing of them reaches a published tree. In a mirror clone of REPO that cannot push (no
# "private" remote, origin's push URL /dev/null), with the project's identity:
#   1 the tools = the tools ref with tools-part laid in; lib/skel-lib = that commit with lib-part; the clone's lab
#     pushable list with lib/skel-lib (the clone only)
#   2 the measuring tree: release.sh TREE_ONLY (the tips), committed (MC), as update.sh's host stage
#   3 the host stage of a first measurement: the descriptor's fetch and build on every board; kinds.py carry (no stored
#     record, as a first measurement has none); the sizes and the slot program (kinds.py slots: the library's lines
#     unchanged); kinds.py plan from every image to measure
#   4 kind-boards.sh with the board script as it is and the stand-in runner (bench/run-standin.py: no board, no probe;
#     VL_SKEL_RUNNER), stand-in option registers; its records stage
#   5 kinds.py place (dated) into the library's worktree, committed; the writers (write_configs.py --kind skel) on a
#     tree joined after it, the library's new results taken, committed
#   6 the roll's check: roll.sh REPO RW - (the branch has the tools), every record MATCH
#   7 the pages' part on the results the writers just wrote: site-part/lay.sh on a tree joined after the roll, then
#     site/gate/release-gate.sh --only join-pages,contract,generators,page-build,mcp-tests,site-tests
# No board write (the stand-in counts its "writes": one per board, as planned). The work directory goes after a pass and
# stays after a failure (named). Runs under tag.sh's host lock: it takes
# none itself (run it alone under `flock "$VL_HOST_LOCK"`). Prints ok/FAIL lines and "test_skeleton: N cases not as
# expected"; exit 1 when one is, 2 when a step could not run.
set -u
export LC_ALL=C
[ $# = 1 ] || { sed -n '2,22p' "$0" >&2; exit 2; }
SRC=$(cd "$1" && pwd)
H=$(cd "$(dirname "$0")" && pwd)
SK=refs/heads/kind-skeleton
fails=0
ok() { echo "ok   $*"; }
bad() { echo "FAIL $*"; fails=$((fails + 1)); }
die() { echo "test_skeleton: $*"; echo "test_skeleton: could not run"; exit 2; }
git -C "$SRC" rev-parse -q --verify "$SK" >/dev/null || die "no $SK in $SRC"
W=$(mktemp -d "${TMPDIR:-/tmp}/skel.XXXXXX") || exit 2
echo "test_skeleton: work $W"
R=$W/repo.git
P=(-c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null)
git clone -q --mirror --local "$SRC" "$R" || die "clone"
git -C "$R" remote set-url --push origin /dev/null/no-push && git -C "$R" config remote.origin.mirror false
git -C "$R" config user.name verified-libs && git -C "$R" config user.email contact@verified-libs.org
git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
mkdir -p "$W/sk" && git -C "$R" archive "$SK" | tar -x -C "$W/sk" || die "the parts"

# 1 the tools with tools-part; lib/skel-lib; the clone's lab
git -C "$R" worktree add -q --detach "$W/tw" refs/heads/tools || die "tools worktree"
cp -a "$W/sk/tools-part/." "$W/tw/" && git -C "$W/tw" add -A && git -C "$W/tw" "${P[@]}" commit -q -m "the template kind's tools part" || die "tools commit"
TC=$(git -C "$W/tw" rev-parse HEAD); git -C "$R" update-ref refs/heads/tools "$TC"
# a tag of the clone's tools (the trees' RELEASE names their tools by a tag: the pages read its version): the newest
# tools tag with ".1", in the clone only
TN=$(git -C "$R" describe --tags --abbrev=0 --match 'tools-v*' "$TC^") || die "no tools tag"; TN=$TN.1
git -C "$R" tag "$TN" "$TC" || die "the clone's tools tag $TN"
cp -a "$W/sk/lib-part/." "$W/tw/" && git -C "$W/tw" add -A && git -C "$W/tw" "${P[@]}" commit -q -m "skel-lib: its part" || die "lib commit"
git -C "$R" update-ref refs/heads/lib/skel-lib "$(git -C "$W/tw" rev-parse HEAD)"
git -C "$R" worktree add -q --detach "$W/lab" refs/heads/lab || die "lab worktree"
echo lib/skel-lib >> "$W/lab/lab/model/pushable.txt" && git -C "$W/lab" "${P[@]}" commit -q -am "the clone: lib/skel-lib pushable" || die "lab commit"
git -C "$R" update-ref refs/heads/lab "$(git -C "$W/lab" rev-parse HEAD)"
ok "the parts laid in a clone that cannot push: tools ${TC:0:12}, lib/skel-lib, the clone's lab"
# the tools under test with the kind laid in (kinds.py, release.sh, kind-boards.sh, roll.sh read their own tree's
# descriptors and scripts): the clone's tools worktree
TL=$W/tw/lab/tools/model

# 2 the measuring tree
git -C "$R" show refs/heads/lab:lab/model/pushable.txt > "$W/pushable.txt"
TREE_ONLY=1 TIPS=1 TOOLS_REF="$TN" TIPS_MAP="lib/skel-lib:refs/heads/lib/skel-lib" bash "$TL/release.sh" "$R" "$W/m" "$W/pushable.txt" refs/scratch/unused \
    > "$W/m.log" 2>&1 || die "the measuring tree ($W/m.log)"
T=$W/m/tree
git -C "$T" init -q && git -C "$T" add -A >/dev/null && git -C "$T" "${P[@]}" commit -q -m "measuring tree of the template kind" || die "measuring commit"
MC=$(git -C "$T" rev-parse HEAD); git -C "$R" fetch -q "$T" "HEAD:refs/measure/skel-template" || die "measuring ref"
[ -d "$T/kinds/skel" ] && [ -f "$T/kinds/skel/adapter_skel_sum.c" ] && ok "the measuring tree holds the kind and the stand-in's adapter (MC ${MC:0:12})" \
    || bad "the measuring tree lacks kinds/skel or the stand-in's adapter"

# 3 the host stage of a first measurement
ME=$(python3 -I "$T/lab/tools/lib-mirror.py" env "${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}") || die "the library mirror lacks a pin"
eval "$ME"
export VL_SKEL_LIBS_FROM=$W/libs
(cd "$T/kinds/skel" && LIBS=$W/libs bash fetch.sh) > "$W/fetch.log" 2>&1 || die "fetch ($W/fetch.log)"
KM=$TL/kinds.py
ADS=$(python3 -I "$KM" list "$T" skel-lib | awk '$1 == "skel" {print $2}')
[ "$ADS" = adapter_skel_sum ] && ok "kinds.py list: the kind skel, adapter_skel_sum" || bad "kinds.py list: '$ADS'"
(cd "$T/kinds/skel" && LIBS=$W/libs timeout 3600 bash bench/onebuild.sh table) > "$W/build.log" 2>&1 \
    && ok "the images and bundles of six boards build" || { bad "the build ($W/build.log)"; echo "test_skeleton: $fails cases not as expected"; exit 1; }
python3 -I "$KM" carry "$T" skel "$ADS" > "$W/carry.txt"; rc=$?
[ $rc = 3 ] && grep -q '^adapter_skel_sum: no stored record to carry$' "$W/carry.txt" \
    && ok "kinds.py carry: no stored record (a first measurement)" || bad "kinds.py carry: exit $rc ($(head -n 2 "$W/carry.txt" | paste -sd'|'))"
cp "$T/kinds/skel/slots.txt" "$W/slots.before"
(cd "$T/kinds/skel" && LIBS=$W/libs timeout 3600 bash bench/onebuild.sh sizes && python3 -I bench/skelslots.py assign build/v2/*/sizes.json) \
    > "$W/slots.log" 2>&1 || bad "the sizes and the slot program ($W/slots.log)"
python3 -I "$KM" slots "$T" "$T" skel-lib skel "$W/slots.before" > "$W/slots.txt" 2>&1
[ "$(cat "$W/slots.txt")" = unchanged ] && ok "the slot program on the new sizes: the library's lines unchanged" || bad "kinds.py slots: $(head -n 3 "$W/slots.txt" | paste -sd'|')"
for fb in nrf5340 rp2350 samd20 stm32g0b1 stm32g474 stm32h723; do echo "$ADS skel $fb: 8 recorded (first measurement), 8 built: DIFFERS"; done > "$W/carry-first.txt"
python3 -I "$KM" plan "$T" skel "$ADS" "$W/carry-first.txt" > "$W/plan.txt" || die "kinds.py plan"
[ "$(awk '{s += $2} END {print s}' "$W/plan.txt")" = 6 ] && ok "kinds.py plan: one bundle per board, 6 writes" || bad "kinds.py plan: $(paste -sd'|' "$W/plan.txt")"

# 4 the boards with the stand-in runner
mkdir -p "$W/host"
printf 'MC=%s\nT=%s\n' "$MC" "$T" > "$W/vars.sh"
echo "skel $ADS" > "$W/host/kinds-differ.txt"
awk '$1=="tools"{print "tools",$3} $1=="lib"{print "lib/"$2,$3}' "$T/RELEASE" > "$W/host/commits.txt"
sed 's/^/skel /' "$W/plan.txt" > "$W/kinds-plan.txt"
for p in nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20; do
    mkdir -p "$W/k-skel/boards/${p%:*}/log"
    printf '{"schema": "board-options/1", "board": "%s", "time": "2000-01-01T00:00:00Z", "regions": [{"name": "stand-in", "words": ["0x00000000"]}]}\n' \
        "${p#*:}" > "$W/k-skel/boards/${p%:*}/log/options.json"
done
env -u VL_HOST_LOCK VL_REPO="$R" VL_SKEL_RUNNER=run-standin.py bash "$TL/kind-boards.sh" "$W" > "$W/boards.log" 2>&1; rc=$?
[ $rc = 0 ] && grep -q 'the kinds. boards: done (6 boards)' "$W/boards.log" && ok "kind-boards.sh: six boards done with the stand-in runner" \
    || { bad "kind-boards.sh: exit $rc ($(tail -n 2 "$W/boards.log" | paste -sd'|'))"; echo "test_skeleton: $fails cases not as expected"; exit 1; }
nr=$(find "$W"/boards/*/records-skel/records/skel -name '*.json' | wc -l)
[ "$nr" = 6 ] && ok "the records stage: one record per board ($nr)" || bad "the records stage: $nr records"

# 5 place and the writers
WT=$W/wt; git -C "$R" worktree add -q --detach "$WT" refs/heads/lib/skel-lib || die "the library's worktree"
KA=$W/kind-skel-records; mkdir -p "$KA"; for d in "$W"/boards/*/records-skel; do cp -a "$d/records" "$KA/"; done
MT=$TN
python3 -I "$KM" place "$WT" skel-lib skel "$KA" "$MC" "$MT" > "$W/place.txt"; rc=$?
nd=$(grep -c '/records/skel-20[0-9-]*/[a-z0-9]*\.json$' "$W/place.txt")
[ $rc = 0 ] && [ "$nd" = 6 ] && ok "kinds.py place: six dated records (configs/skel-sum/records/skel-<date>/<board>.json)" || bad "kinds.py place: exit $rc, $nd dated records"
git -C "$WT" add -A libs && git -C "$WT" "${P[@]}" commit -q -m "skel-lib: its records" || die "records commit"
git -C "$R" update-ref refs/heads/lib/skel-lib "$(git -C "$WT" rev-parse HEAD)"
TREE_ONLY=1 TIPS=1 TOOLS_REF="$TN" TIPS_MAP="lib/skel-lib:refs/heads/lib/skel-lib" bash "$TL/release.sh" "$R" "$W/wtree" "$W/pushable.txt" refs/scratch/unused \
    > "$W/wtree.log" 2>&1 || die "the writers' tree ($W/wtree.log)"
python3 -I "$W/wtree/tree/lab/tools/model/write_configs.py" "$W/wtree/tree" "$W/wout" --kind skel > "$W/writers.log" 2>&1 || bad "the writers ($W/writers.log)"
n=0; (cd "$W/wout" && find libs/skel-lib -type f) > "$W/wout.txt"
while read -r f; do mkdir -p "$(dirname "$WT/$f")"; cp "$W/wout/$f" "$WT/$f"; n=$((n + 1)); done < "$W/wout.txt"
nres=$(grep -c '/results/' "$W/wout.txt")
[ "$nres" = 12 ] && grep -q 'skel-sum/use.json$' "$W/wout.txt" && ok "the writers: use.json and 12 results (cycles and size on six boards)" || bad "the writers: $nres results"
git -C "$WT" add -A libs && git -C "$WT" "${P[@]}" commit -q -m "skel-lib: the writers' results" || die "writers commit"
git -C "$R" update-ref refs/heads/lib/skel-lib "$(git -C "$WT" rev-parse HEAD)"
python3 -I - "$W/wout" <<'PY' && ok "a result names its dated record, the tools tag and the library's branch" || bad "a result's fields"
import glob, json, sys
r = json.load(open(glob.glob(sys.argv[1] + "/libs/skel-lib/**/results/cycles-nrf5340dk-*.json", recursive=True)[0]))
assert r["source"][0].startswith("libs/skel-lib/skel/skel-lib/configs/skel-sum/records/skel-20"), r["source"]
assert r["tools"] and r["source_branch"] == ["the configuration's library branch"], (r["tools"], r["source_branch"])
assert set(r["values"]) == {"on", "off"} and "sum" in r["values"]["on"], r["values"]
PY

# 6 the roll's check
git -C "$R" worktree add -q "$W/rw" lib/skel-lib || die "the roll's worktree"
WORK=$W/roll bash "$TL/roll.sh" "$R" "$W/rw" - > "$W/roll.log" 2>&1; rc=$?
[ $rc = 0 ] && grep -qE '^check lib/skel-lib: 6 of 6 MATCH' "$W/roll/summary.txt" && ok "the roll's check: 6 of 6 MATCH, the ledger lines committed" \
    || bad "the roll's check: exit $rc ($(tail -n 1 "$W/roll/summary.txt" 2>/dev/null | cut -c1-120))"

# 7 the pages, on the results the writers just wrote
TREE_ONLY=1 TIPS=1 TOOLS_REF="$TN" TIPS_MAP="lib/skel-lib:refs/heads/lib/skel-lib" bash "$TL/release.sh" "$R" "$W/ptree" "$W/pushable.txt" refs/scratch/unused \
    > "$W/ptree.log" 2>&1 || die "the pages' tree ($W/ptree.log)"
C=$W/ptree/tree
bash "$W/sk/site-part/lay.sh" "$C" > "$W/lay.log" 2>&1 || bad "site-part/lay.sh ($W/lay.log)"
(cd "$C" && bash site/gate/release-gate.sh "$C" "$W/gate" --lab "$W/lab" --only join-pages,contract,generators,page-build,mcp-tests,site-tests) \
    > "$W/gate.log" 2>&1 && ok "the pages' part on these results: the gate's steps pass" || bad "the pages' gate steps ($W/gate.log: $(grep -m1 FAIL "$W/gate.log" | cut -c1-100))"
echo "test_skeleton: $fails cases not as expected"
[ "$fails" = 0 ] || { echo "  (work kept: $W)"; exit 1; }
rm -rf "${W:?}"
exit 0
