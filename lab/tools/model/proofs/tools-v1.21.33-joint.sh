#!/bin/bash
# tools-v1.21.33-joint.sh TOOLS-COMMIT: the joint first series (kind-first.sh) with two libraries and stand-in boards, in a mirror
# clone that cannot push: the good path, the four refusals (each with the runner's calls counted), and the removal of
# the library whose roll pushed the joint measuring ref. No board, no probe.
set -u
export LC_ALL=C
SRC=$HOME/vl-dev/newmodel; C=$HOME/vl-scratch/crypto; TC=$1; A=amosnier-sha-2 B=wjcryptlib
declare -A HAND=([$A]=$C/branch-amosnier [$B]=$C/branch-wjcryptlib)
W=$(mktemp -d "$C/joint2.XXXX"); echo "work $W"; R=$W/repo.git; nbad=0
die() { echo "joint2: $*"; exit 2; }
ok() { echo "ok   $*"; }; bad() { echo "BAD  $*"; nbad=$((nbad + 1)); }
P=(-c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null)
git clone -q --mirror --local "$SRC" "$R" || die clone
git -C "$R" remote set-url --push origin /dev/null/no-push && git -C "$R" config remote.origin.mirror false
git -C "$R" config user.name verified-libs && git -C "$R" config user.email contact@verified-libs.org
git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
echo "$SRC/.git/objects" >> "$R/objects/info/alternates"
git -C "$R" update-ref refs/heads/tools "$TC" || die "tools ref"
TN=$(git -C "$R" describe --tags --abbrev=0 --match 'tools-v*' "$TC^").1; git -C "$R" tag "$TN" "$TC" || die tag
git -C "$R" worktree add -q --detach "$W/tw" "$TC" || die "tools worktree"
n=0
for l in $A $B; do
    git -C "$R" worktree add -q --detach "$W/lw-$l" "$TC" || die "worktree $l"
    python3 -I "$W/tw/lab/tools/model/starter.py" "$W/tw" crypto "$C/inputs/$l.tsv" "$W/lw-$l" > "$W/starter-$l.log" 2>&1 || die "starter $l"
    cp -a "${HAND[$l]}/libs/." "$W/lw-$l/libs/" && git -C "$W/lw-$l" add -A && git -C "$W/lw-$l" "${P[@]}" commit -q -m "$l: its part" || die "commit $l"
    git -C "$R" update-ref "refs/heads/lib/$l" "$(git -C "$W/lw-$l" rev-parse HEAD)" && git -C "$R" worktree remove --force "$W/lw-$l"
    u=$(awk -F'\t' '$1 == "url" {print $2}' "$C/inputs/$l.tsv"); m=$(ls -d "$HOME"/vl-scratch/lib-mirror/*-"$(basename "$u" .git)".git | head -n 1)
    export "GIT_CONFIG_KEY_$n=url.file://$m.insteadOf" "GIT_CONFIG_VALUE_$n=$u"; n=$((n + 1)); export GIT_CONFIG_COUNT=$n
done
git -C "$R" worktree add -q --detach "$W/lab" refs/heads/lab || die lab
echo "export VL_HOST_LOCK=$W/host.lock   # the clone's own (joint2.sh)" >> "$W/lab/lab/model/host-env.sh"
git -C "$W/lab" "${P[@]}" commit -q -am "the clone: its own host lock" && git -C "$R" update-ref refs/heads/lab "$(git -C "$W/lab" rev-parse HEAD)" || die "lab commit"
git -C "$R" worktree remove --force "$W/lab"
git clone -q --bare --local "$R" "$W/private.git" && git -C "$R" remote add private "$W/private.git" || die "private remote"
mkdir "$W/libs0"; : > "$W/calls"
export VL_REPO=$R VL_UPDATE_DIR=$W/u VL_ROLL_DIR=$W/rolls VL_CRYPTO_LIBS_FROM=$W/libs0 VL_CRYPTO_RUNNER=$W/tw/lab/tools/model/proofs/tools-v1.21.33-runner-logged.py VL_CALLS=$W/calls VL_STANDIN_DATE=2000-01-01
opts() { for p in nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20; do
    mkdir -p "$1/k-crypto/boards/${p%:*}/log"
    printf '{"schema": "board-options/1", "board": "%s", "time": "2000-01-01T00:00:00Z", "regions": [{"name": "stand-in", "words": ["0x00000000"]}]}\n' "${p#*:}" > "$1/k-crypto/boards/${p%:*}/log/options.json"; done; }
for l in $A $B first-crypto; do opts "$W/u/$l"; done
M=$W/tw/lab/tools/model; pin() { awk -F'\t' '$1 == "pin" {print $2}' "$C/inputs/$1.tsv"; }
calls() { grep -c . "$W/calls"; }
run() { local lg=$1; shift; "$@" > "$W/$lg.log" 2>&1; rc=$?; echo "$(date -u +%T) $lg: exit $rc: $(tail -n 1 "$W/$lg.log" | cut -c1-170)"; return $rc; }
refused() {   # LABEL WANT CMD...: exit 2 with WANT in the output, no runner call, the library's boards stage not done
    local lb=$1 want=$2 c0 c1; shift 2; c0=$(calls); run "$lb" "$@"; local r=$?; c1=$(calls)
    [ $r = 2 ] && grep -q -- "$want" "$W/$lb.log" && [ "$c0" = "$c1" ] && [ ! -e "$W/u/$B/boards.done" ] && ok "refused: $lb (calls $c0 -> $c1)" || bad "$lb: exit $r, calls $c0 -> $c1"; }

run slots bash "$M/kind-first.sh" slots crypto $A $B || die slots
run a-host bash "$M/update.sh" add $A "$(pin $A)" --to compare || die "a-host"
run a-nrf bash "$M/update.sh" add $A "$(pin $A)" --boards nrf5340dk || die "a-nrf"
echo "calls after $A's own nRF5340 run: $(calls)"
run host bash "$M/kind-first.sh" host crypto $A $B || die host
bash "$M/kind-first.sh" boards crypto --max-writes 0 --skip "nrf5340dk:$A" > "$W/plan0.log" 2>&1; N=$(sed -n 's/.*up to \([0-9]*\) writes.*/\1/p' "$W/plan0.log" | head -n 1); echo "plan: $N writes"
[ "${N:-0}" -gt 0 ] || die "no plan"
refused above-cap "above the cap" bash "$M/kind-first.sh" boards crypto --max-writes $((N - 1)) --skip "nrf5340dk:$A"
export VL_STANDIN_DATE=2000-01-02
run boards bash "$M/kind-first.sh" boards crypto --max-writes "$N" --skip "nrf5340dk:$A" || die boards
echo "calls after the joint run: $(calls)"; grep -h -E 'done: [0-9]+ writes' "$W/boards.log"
run b-host bash "$M/update.sh" add $B "$(pin $B)" --to compare || die "b-host"
UB=$W/u/$B; J=$W/u/first-crypto; REC=$(ls "$J"/boards/sam-d20-xpro/records-crypto/records/crypto/samd20/adapter_wjcryptlib_sha256.json) || die "no joint record"
cp "$REC" "$W/rec.keep"; cp "$UB/host/commits.txt" "$W/commits.keep"
python3 -I -c "
import json, sys
d = json.load(open(sys.argv[1])); s = d['images'][3]['image_sha256']; d['images'][3]['image_sha256'] = ('0' if s[0] != '0' else '1') + s[1:]
json.dump(d, open(sys.argv[1], 'w'), indent=1)" "$REC"
refused other-image "images are not the" bash "$M/kind-first.sh" take crypto $B; cp "$W/rec.keep" "$REC"
sed -i 's/^tools ./tools x/' "$UB/host/commits.txt"
refused other-tools "nothing taken" bash "$M/kind-first.sh" take crypto $B; cp "$W/commits.keep" "$UB/host/commits.txt"
refused from-place "boards, is not done" bash "$M/update.sh" add $B "$(pin $B)" --from place
[ ! -d "$UB/boards" ] || [ -z "$(find "$UB/boards" -name '*.json' | head -n 1)" ] && ok "nothing copied by the refusals" || bad "files in $UB/boards after the refusals"
c0=$(calls)
run take-b bash "$M/kind-first.sh" take crypto $B || bad take-b
run take-a bash "$M/kind-first.sh" take crypto $A || bad take-a
grep -h -E 'images as built|taken' "$W/take-a.log"
for l in $A $B; do run "add-$l" bash "$M/update.sh" add $l "$(pin $l)" && ok "$l: add to its end" || bad "$l: add"
    m=$(grep -c $'\tMATCH\t' "$W/u/$l/roll/results.tsv"); t=$(grep -c . "$W/u/$l/roll/results.tsv"); [ "$m" = 7 ] && [ "$t" = 7 ] && ok "$l: roll $m of $t MATCH" || bad "$l: roll $m of $t MATCH"; done
[ "$(calls)" = "$c0" ] && ok "no board call after the joint run ($c0)" || bad "calls $c0 -> $(calls)"
REF=$(sed -n 's/^REF=//p' "$J/vars.sh"); echo "$REF"; case $REF in *$A*|*$B*) bad "the ref names a library" ;; *) ok "the joint ref names no library" ;; esac
git -C "$W/private.git" rev-parse -q --verify "$REF" >/dev/null && ok "$A's roll pushed the joint ref" || bad "the joint ref is not on the remote"

# the removal: A's branch gone, out of the pushable list; a release tree of the rest at their passed checks; B's records
# verified as a reader does: a copy of that tree without git, none of the lab's variables but the library copies
git -C "$R" show refs/heads/lab:lab/model/pushable.txt | grep -v '^#' | grep -vx "lib/$A" > "$W/pushable.rest"
grep -qx "lib/$B" "$W/pushable.rest" || bad "lib/$B is not pushable"
git -C "$R" update-ref -d "refs/heads/lib/$A" "$(git -C "$R" rev-parse "refs/heads/lib/$A")"
run release-tree env TREE_ONLY=1 bash "$M/release.sh" "$R" "$W/rel" "$W/pushable.rest" refs/scratch/unused
grep -E "^lib ($A|$B) " "$W/rel/tree/RELEASE"; grep -q "^lib $B " "$W/rel/tree/RELEASE" && ! grep -q "^lib $A " "$W/rel/tree/RELEASE" && ok "the release tree holds $B and not $A" || bad "RELEASE"
cp -a "$W/rel/tree" "$W/reader" || die reader
cd "$W/reader" || exit 2
RD=(env -u VL_REPO -u VL_TREE -u VL_UPDATE_DIR -u VL_ROLL_DIR -u VL_CRYPTO_RUNNER)
run reader-boards "${RD[@]}" bash kinds/crypto/bench/cryptoverify.sh libs/$B/crypto/*/configs/*/records/crypto-2*/*.json; grep -E 'MATCH|DIFFERS|ground' "$W/reader-boards.log" | cut -c1-170
[ "$(grep -c -E '^crypto-[0-9-]+/[a-z0-9]+: MATCH' "$W/reader-boards.log")" = 6 ] && ok "a reader's verify: 6 of 6 MATCH without $A" || bad "a reader's verify"
run reader-host "${RD[@]}" bash kinds/crypto/bench/cryptohostverify.sh libs/$B/crypto/*/configs/*/records/crypto-host-*/host.json && ok "a reader's host verify" || bad "a reader's host verify"
echo "joint2: $nbad bad"
