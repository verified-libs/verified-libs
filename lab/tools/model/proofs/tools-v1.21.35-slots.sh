#!/bin/bash
# slotstest.sh TOOLS-COMMIT: kind-first.sh slots with the full table, in a mirror clone that cannot push, with wolfCrypt and
# WjCryptLib without their slot lines. (1) with onecrypto.py's layout rule of tools-v1.21.33: must stop at the table, no
# branch moved; (2) with TOOLS-COMMIT's own: every board's table builds, both branches get their lines. No board.
set -u
export LC_ALL=C
SRC=$HOME/vl-dev/newmodel; C=$HOME/vl-scratch/crypto; TC=$1; LIBS="wjcryptlib wolfssl"
W=$(mktemp -d "$C/slotstest.XXXX"); echo "work $W"; R=$W/repo.git; nbad=0
die() { echo "slotstest: $*"; exit 2; }
ok() { echo "ok   $*"; }; bad() { echo "BAD  $*"; nbad=$((nbad + 1)); }
P=(-c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null)
git clone -q --mirror --local "$SRC" "$R" || die clone
git -C "$R" remote set-url --push origin /dev/null/no-push && git -C "$R" config remote.origin.mirror false
git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
echo "$SRC/.git/objects" >> "$R/objects/info/alternates"
git -C "$R" worktree add -q --detach "$W/lab" refs/heads/lab || die lab
echo "export VL_HOST_LOCK=$W/host.lock   # the clone's own (slotstest.sh; the caller holds the host's)" >> "$W/lab/lab/model/host-env.sh"
git -C "$W/lab" "${P[@]}" commit -q -am "the clone: its own host lock" && git -C "$R" update-ref refs/heads/lab "$(git -C "$W/lab" rev-parse HEAD)" || die "lab commit"
git -C "$R" worktree remove --force "$W/lab"
n=0
for l in $LIBS; do
    u=$(awk -F'\t' '$1 == "url" {print $2}' "$C/inputs/$l.tsv"); m=$(ls -d "$HOME"/vl-scratch/lib-mirror/*-"$(basename "$u" .git)".git | head -n 1)
    export "GIT_CONFIG_KEY_$n=url.file://$m.insteadOf" "GIT_CONFIG_VALUE_$n=$u"; n=$((n + 1)); export GIT_CONFIG_COUNT=$n
done
mkdir "$W/libs0"
one() {   # NAME TOOLS-COMMIT TAG
    local nm=$1 tc=$2 tn=$3 l f rc
    git -C "$R" update-ref refs/heads/tools "$tc" && git -C "$R" tag "$tn" "$tc" && git -C "$R" worktree add -q --detach "$W/tw-$nm" "$tc" || die "tools $nm"
    for l in $LIBS; do   # the branch's part on these tools, its slot lines taken back to the starter's comment line
        git -C "$R" worktree add -q --detach "$W/lw" "$tc" && git -C "$R" archive "refs/work/crypto/$l" "libs/$l" | tar -x -C "$W/lw" || die "$l"
        git -C "$W/lw" add -A && git -C "$W/lw" "${P[@]}" commit -q -m "$l: its part, no slot lines" && git -C "$R" update-ref "refs/heads/lib/$l" "$(git -C "$W/lw" rev-parse HEAD)" || die "$l commit"
        git -C "$R" worktree remove --force "$W/lw"
    done
    before=$(git -C "$R" rev-parse $(printf 'refs/heads/lib/%s ' $LIBS) | tr '\n' ' ')
    VL_REPO=$R VL_UPDATE_DIR=$W/u-$nm VL_CRYPTO_LIBS_FROM=$W/libs0 bash "$W/tw-$nm/lab/tools/model/kind-first.sh" slots crypto $LIBS > "$W/$nm.log" 2>&1; rc=$?
    after=$(git -C "$R" rev-parse $(printf 'refs/heads/lib/%s ' $LIBS) | tr '\n' ' ')
    echo "$(date -u +%T) $nm: exit $rc: $(tail -n 1 "$W/$nm.log" | cut -c1-260)"; return $rc
}
T34=$(git -C "$R" rev-parse "$TC") || die "$TC"
git -C "$R" worktree add -q --detach "$W/old" "$T34" && git -C "$R" show tools-v1.21.33:kinds/crypto/bench/onecrypto.py.tools > "$W/old/kinds/crypto/bench/onecrypto.py.tools" \
    && git -C "$W/old" "${P[@]}" commit -q -am "the layout rule of tools-v1.21.33" || die old
OLD=$(git -C "$W/old" rev-parse HEAD); git -C "$R" worktree remove --force "$W/old"
one oldrule "$OLD" tools-v1.21.35.1; rc=$?
[ $rc = 2 ] && [ "$before" = "$after" ] && grep -q 'no slot line committed' "$W/oldrule.log" && [ ! -e "$W/u-oldrule/first-crypto/slots.table" ] \
    && ok "the old rule: stopped at the table, both branches unmoved, no slots.table" || bad "the old rule: exit $rc"
grep -h 'every image of the table' "$W/oldrule.log"; f=$(sed -n 's/.*(\(.*table-.*\.log\)).*/\1/p' "$W/oldrule.log" | tail -n 1); [ -f "$f" ] && tail -n 2 "$f" | cut -c1-250
one newrule "$T34" tools-v1.21.35.2; rc=$?
[ $rc = 0 ] && [ "$(grep -c 'every image of the table' "$W/newrule.log")" = 6 ] && ok "the present rule: six tables, exit 0" || bad "the present rule: exit $rc"
for l in $LIBS; do
    a=$(git -C "$R" show "refs/heads/lib/$l:libs/$l/crypto/$l/frag/kinds/crypto/slots.txt" | cut -f2- | grep -vc '^#'); d=$(git -C "$R" diff --name-only "refs/heads/lib/$l~1" "refs/heads/lib/$l")
    [ "$a" -gt 0 ] && [ "$d" = "libs/$l/crypto/$l/frag/kinds/crypto/slots.txt" ] && ok "$l: $a slot lines in one commit, nothing else" || bad "$l: $a lines, $d"
done
grep -h 'every image of the table' "$W/newrule.log" | cut -c1-80; echo "slotstest: $nbad bad"
