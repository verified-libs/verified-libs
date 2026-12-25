#!/bin/bash
# chain.sh TOOLS-COMMIT INPUT HAND-DIR: the cryptographic-primitives kind's chain for one library, as the kind
# skeleton's runner (lab/tools/model/test_skeleton.sh) runs its own: in a mirror clone of the repository (its own
# "private" remote a scratch copy; origin cannot push), the tools at TOOLS-COMMIT (tagged in the clone as the newest
# tools tag with ".1"), lib/<lib> made by the starter from INPUT and the hand part HAND-DIR (libs/...) laid over it,
# the clone's lab with its own host lock; then update.sh add <lib> <pin> through every stage with the stand-in runner
# (VL_CRYPTO_RUNNER=run-standin.py: no board, no probe; the runs dated 2000-01-01). The library is served by the
# library mirror. Work kept in the directory it prints.
set -u
export LC_ALL=C
SRC=$HOME/vl-dev/newmodel; TC=$1 INPUT=$2 HAND=$3
LIB=$(awk -F'\t' '$1 == "lib" {print $2}' "$INPUT"); PIN=$(awk -F'\t' '$1 == "pin" {print $2}' "$INPUT")
URL=$(awk -F'\t' '$1 == "url" {print $2}' "$INPUT")
W=$(mktemp -d "$HOME/vl-scratch/crypto/chain.XXXX"); echo "chain: work $W"
die() { echo "chain: $*"; exit 2; }
R=$W/repo.git
P=(-c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null)
git clone -q --mirror --local "$SRC" "$R" || die clone
git -C "$R" remote set-url --push origin /dev/null/no-push && git -C "$R" config remote.origin.mirror false
git -C "$R" config user.name verified-libs && git -C "$R" config user.email contact@verified-libs.org
git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
echo "$SRC/.git/objects" >> "$R/objects/info/alternates"
git -C "$R" update-ref refs/heads/tools "$TC" || die "tools ref"
TN=$(git -C "$R" describe --tags --abbrev=0 --match 'tools-v*' "$TC^") || die "no tools tag"; TN=$TN.1
git -C "$R" tag "$TN" "$TC" || die "the clone's tools tag"
git -C "$R" worktree add -q --detach "$W/tw" "$TC" || die "tools worktree"
python3 -I "$W/tw/lab/tools/model/starter.py" "$W/tw" crypto "$INPUT" "$W/tw" > "$W/starter.log" 2>&1 || die "the starter ($W/starter.log)"
( cd "$HAND" && find libs -type f ) | while read -r f; do [ -f "$W/tw/$f" ] || echo "$f"; done > "$W/hand-not-laid.txt"
# a library's own extra files (files/: an adapter's own header, a library's user configuration) are the hand part's
grep -v '/files/' "$W/hand-not-laid.txt" > "$W/hand-not-laid-x.txt"
[ -s "$W/hand-not-laid-x.txt" ] && die "hand files the starter did not lay, outside files/ ($W/hand-not-laid-x.txt)"
cp -a "$HAND/libs/." "$W/tw/libs/" && git -C "$W/tw" add -A && git -C "$W/tw" "${P[@]}" commit -q -m "$LIB: its part (the starter's unit and the hand part)" || die "lib commit"
git -C "$R" update-ref "refs/heads/lib/$LIB" "$(git -C "$W/tw" rev-parse HEAD)"
git -C "$R" worktree add -q --detach "$W/lab" refs/heads/lab || die "lab worktree"
echo "export VL_HOST_LOCK=$W/host.lock   # the clone's own (chain.sh)" >> "$W/lab/lab/model/host-env.sh"
git -C "$W/lab" "${P[@]}" commit -q -am "the clone: its own host lock" || die "lab commit"
git -C "$R" update-ref refs/heads/lab "$(git -C "$W/lab" rev-parse HEAD)"
git -C "$R" worktree remove --force "$W/lab" || die "lab worktree"
git clone -q --bare --local "$R" "$W/private.git" && git -C "$R" remote add private "$W/private.git" || die "the clone's private remote"
MIR=$(ls -d "${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}"/*-"$(basename "$URL" .git)".git 2>/dev/null | head -n 1)
[ -n "$MIR" ] && git -C "$MIR" cat-file -e "$PIN^{commit}" || die "the library mirror lacks $LIB's pin"
mkdir -p "$W/libs0"
U=$W/u/$LIB
for p in nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20; do
    mkdir -p "$U/k-crypto/boards/${p%:*}/log"
    printf '{"schema": "board-options/1", "board": "%s", "time": "2000-01-01T00:00:00Z", "regions": [{"name": "stand-in", "words": ["0x00000000"]}]}\n' \
        "${p#*:}" > "$U/k-crypto/boards/${p%:*}/log/options.json"
done
env VL_REPO="$R" VL_UPDATE_DIR="$W/u" VL_ROLL_DIR="$W/rolls" VL_CRYPTO_LIBS_FROM="$W/libs0" VL_CRYPTO_RUNNER=run-standin.py \
    VL_STANDIN_DATE=2000-01-01 GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0="url.file://$MIR.insteadOf" GIT_CONFIG_VALUE_0="$URL" \
    bash "$W/tw/lab/tools/model/update.sh" add "$LIB" "$PIN" > "$W/add.log" 2>&1
echo "chain: add exit $? ($(tail -n 1 "$W/add.log" | cut -c1-200))"
echo "chain: work $W"
