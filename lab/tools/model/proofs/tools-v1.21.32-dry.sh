#!/bin/bash
# tools-v1.21.32 proof: an update whose slot lines change, run --to compare. In two mirrors of a kept skeleton run's
# clone (no private remote: nothing can be pushed), lib/skel-lib at its state after add (999b818722) with one of its
# slot lines taken out, so the slot program must change them; then update.sh update skel-lib PIN2 --to compare with
# tools-v1.21.31.1's update.sh (old: the re-run after the slots commit dropped --to) and with the fixed one (new). The
# boards are the stand-in runner (VL_SKEL_RUNNER): no board, no probe. Expected: old goes on past compare, new stops
# after compare.
set -u
K=$HOME/vl-scratch/starter/tmp/skel.Umkwnz; D=$HOME/vl-scratch/proof32/dry; TW=$HOME/vl-scratch/update/toolswt-a
MIR=$(ls -d "$HOME/vl-scratch/lib-mirror"/*-skel-lib.git | head -n 1)
read -r _ PIN2 V2 V1 < <(grep -v '^#' "$K/sk/update-pin.tsv")
[ -e "$D" ] && { echo "$D exists"; exit 2; }
mkdir -p "$D/libs0"
for V in old new; do
    R=$D/$V/repo.git
    git clone -q --mirror --local "$K/repo.git" "$R" && git -C "$R" remote set-url --push origin /dev/null/no-push \
        && git -C "$R" config remote.origin.mirror false || exit 2
    git -C "$R" config user.name verified-libs; git -C "$R" config user.email contact@verified-libs.org
    git -C "$R" worktree add -q --detach "$D/$V/base" 999b818722 || exit 2
    F=$D/$V/base/libs/skel-lib/skel/skel-lib/frag/kinds/skel/slots.txt
    sed -i '$d' "$F" && git -C "$D/$V/base" -c core.hooksPath=/dev/null commit -q -am "scratch: one slot line taken out (the slot program must change them)" || exit 2
    git -C "$R" update-ref refs/heads/lib/skel-lib "$(git -C "$D/$V/base" rev-parse HEAD)" && git -C "$R" worktree remove --force "$D/$V/base"
    mkdir -p "$D/$V/tools" && git -C "$K/tw" archive HEAD | tar -x -C "$D/$V/tools" || exit 2
    [ $V = new ] && cp "$TW/lab/tools/model/update.sh" "$D/$V/tools/lab/tools/model/update.sh"
    env VL_REPO="$R" VL_UPDATE_DIR="$D/$V/u" VL_ROLL_DIR="$D/$V/rolls" VL_SKEL_LIBS_FROM="$D/libs0" VL_SKEL_RUNNER=run-standin.py \
        VL_STANDIN_DATE=2000-01-02 GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0="url.file://$MIR.insteadOf" GIT_CONFIG_VALUE_0=https://example.invalid/skel-lib.git \
        timeout 3600 bash "$D/$V/tools/lab/tools/model/update.sh" update skel-lib "$PIN2" --version "$V2" --old-version "$V1" --to compare \
        > "$D/$V.out" 2>&1
    echo "$V: exit $?"
    grep -E 'slots|stage |stopped' "$D/$V/u/skel-lib/update.log" | sed 's/^[0-9TZ:-]* //' | sed "s/^/  $V: /"
done
