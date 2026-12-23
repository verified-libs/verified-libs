#!/bin/bash
# proof (tools-v1.21.37), TOOLS-COMMIT [SITE-REF]: kind-first.sh with libraries that hold SHA-256's records already (mbedtls, wolfssl, bearssl,
# orion) and a new one (cifra), stand-in boards, in a mirror clone that cannot push. Their ChaCha20-Poly1305
# configurations alone are measured; SHA-256's records, results and slot lines must stay as they are, byte for byte.
# Each step takes the lab host's lock on its own. No board, no probe.
# Run on 2026-12-22 and 23 in pieces, not as one: (1) all but orion's end and the two pin refusals, with update.sh as of
# 6edc9f48 and kind-first.sh as of 958c496d; it stopped at orion, a Rust crate (corrected in 9a04dd9d); (2) the two pin
# refusals; the second showed the pin of a stopped attempt taken (corrected in 3db5421b); (3) both refusals again and orion
# from compare to its roll, with the site part of the new primitive, since Cifra's results were rolled in by then; the
# roll as a call of its own, after the clone got orion's roll worktree, which the real repository has.
set -u
export LC_ALL=C
H=$(cd "$(dirname "$0")" && pwd); SRC=$HOME/vl-dev/newmodel; C=$HOME/vl-scratch/crypto; TC=$(git -C "$SRC" rev-parse "$1^{commit}") || exit 2; OLD="mbedtls wolfssl bearssl orion" NEW="cifra"
W=$(mktemp -d "$C/joint37.XXXX"); echo "work $W"; R=$W/repo.git; nbad=0
die() { echo "joint37: $*"; exit 2; }
ok() { echo "ok   $*"; }; bad() { echo "BAD  $*"; nbad=$((nbad + 1)); }
P=(-c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null)
git clone -q --mirror --local "$SRC" "$R" || die clone
git -C "$R" remote set-url --push origin /dev/null/no-push && git -C "$R" config remote.origin.mirror false
git -C "$R" config user.name verified-libs && git -C "$R" config user.email contact@verified-libs.org
git -C "$R" remote | grep -qx private && git -C "$R" remote remove private
echo "$SRC/.git/objects" >> "$R/objects/info/alternates"
git -C "$R" update-ref refs/heads/tools "$TC" || die "tools ref"
# the site part that knows the new primitive: once the first library's results are rolled in, every measuring tree's
# generators read them (a site without it stops the next library's host stage)
git -C "$R" update-ref refs/heads/site "$(git -C "$R" rev-parse "${2:-refs/heads/site}^{commit}")" || die "site ref"
TN=$(git -C "$R" describe --tags --abbrev=0 --match 'tools-v*' "$TC^").1; git -C "$R" tag "$TN" "$TC" || die tag
git -C "$R" worktree add -q --detach "$W/tw" "$TC" || die "tools worktree"
for l in $OLD $NEW; do   # the library's AEAD part (its work ref) with the tools under test merged in: libs/ its own, all else the tools'
    git -C "$R" worktree add -q --detach "$W/lw-$l" "refs/work/crypto/aead-$l" || die "worktree $l"
    git -C "$W/lw-$l" "${P[@]}" merge -q --no-ff -m "$l: takes $TN" "$TC" > "$W/merge-$l.log" 2>&1 || die "merge $l ($W/merge-$l.log)"
    [ "$(git -C "$R" diff --name-only "$TC" "$(git -C "$W/lw-$l" rev-parse HEAD)" | grep -vc "^libs/$l/")" = 0 ] || die "$l differs from the tools outside libs/$l"
    git -C "$R" update-ref "refs/heads/lib/$l" "$(git -C "$W/lw-$l" rev-parse HEAD)" && git -C "$R" worktree remove --force "$W/lw-$l"
    git -C "$R" rev-parse "refs/heads/lib/$l" > "$W/tip0-$l"
done
cp -a "$HOME/vl-scratch/lib-mirror" "$W/mirror" || die mirror; mkdir -p "$W/mirror/crates"; cp -n "$HOME"/vl-scratch/aead/m/crates/*.crate "$W/mirror/crates/" 2>/dev/null
mkdir -p "$W/fill/t"; git -C "$R" archive "$TC" | tar -x -C "$W/fill/t"; d=(); for l in $OLD $NEW; do mkdir -p "$W/fill/$l"; git -C "$R" archive "refs/heads/lib/$l" "libs/$l" | tar -x -C "$W/fill/$l"; d+=("$W/fill/$l"); done
python3 -I "$W/fill/t/lab/tools/model/join.py" "$W/fill/tree" "$W/fill/t" "${d[@]}" > "$W/fill.log" 2>&1 && python3 -I "$W/fill/tree/lab/tools/lib-mirror.py" fill "$W/mirror" >> "$W/fill.log" 2>&1 || die "the mirror's fill ($W/fill.log: $(tail -n 1 "$W/fill.log" | cut -c1-200))"
rm -rf "${W:?}/fill"
git -C "$R" worktree add -q --detach "$W/lab" refs/heads/lab || die lab
echo "export VL_LIB_MIRROR=$W/mirror   # the clone's own (this proof)" >> "$W/lab/lab/model/host-env.sh"
for l in $NEW; do echo "lib/$l" >> "$W/lab/lab/model/pushable.txt"; done
git -C "$W/lab" "${P[@]}" commit -q -am "the clone: its own mirror" && git -C "$R" update-ref refs/heads/lab "$(git -C "$W/lab" rev-parse HEAD)" || die "lab commit"
git -C "$R" worktree remove --force "$W/lab"
git clone -q --bare --local "$R" "$W/private.git" && git -C "$R" remote add private "$W/private.git" || die "private remote"
mkdir "$W/libs0"; : > "$W/calls"; export VL_REPO=$R VL_UPDATE_DIR=$W/u VL_ROLL_DIR=$W/rolls VL_CRYPTO_LIBS_FROM=$W/libs0 VL_CRYPTO_RUNNER=$H/tools-v1.21.33-runner-logged.py VL_CALLS=$W/calls VL_STANDIN_DATE=2000-01-02
opts() { for p in nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20; do
    mkdir -p "$1/k-crypto/boards/${p%:*}/log"
    printf '{"schema": "board-options/1", "board": "%s", "time": "2000-01-01T00:00:00Z", "regions": [{"name": "stand-in", "words": ["0x00000000"]}]}\n' "${p#*:}" > "$1/k-crypto/boards/${p%:*}/log/options.json"; done; }
opts "$W/u/first-crypto"
M=$W/tw/lab/tools/model; calls() { grep -c . "$W/calls"; }
declare -A PINS NAMES; for l in $OLD $NEW; do f=$(git -C "$R" ls-tree -r --name-only "refs/heads/lib/$l" "libs/$l" | grep 'frag/kinds/crypto/libs.lock')
    n=$l; [ $l = orion ] && n=orion-0.18.2; NAMES[$l]=$n; PINS[$l]=$(git -C "$R" show "refs/heads/lib/$l:$f" | cut -f2 | awk -v n="$n" '$1 == n {print $3; exit}'); [ -n "${PINS[$l]}" ] || die "no pin of $l"; done
run() { local lg=$1; shift; "$@" > "$W/$lg.log" 2>&1; rc=$?; echo "$(date -u +%T) $lg: exit $rc: $(tail -n 1 "$W/$lg.log" | cut -c1-200)"; return $rc; }
refused() { local lb=$1 want=$2 c0; shift 2; c0=$(calls); run "$lb" "$@"; local r=$?; [ $r = 2 ] && grep -q -- "$want" "$W/$lb.log" && [ "$c0" = "$(calls)" ] && ok "refused: $lb" || bad "$lb: exit $r"; }

git -C "$R" update-ref refs/keep/wj "$(git -C "$R" rev-parse refs/heads/lib/wjcryptlib)"   # a library whose every configuration has a record
git -C "$R" worktree add -q --detach "$W/lw-wj" refs/heads/lib/wjcryptlib && git -C "$W/lw-wj" "${P[@]}" merge -q --no-ff -m "wjcryptlib: takes $TN" "$TC" > /dev/null 2>&1 && git -C "$R" update-ref refs/heads/lib/wjcryptlib "$(git -C "$W/lw-wj" rev-parse HEAD)"; git -C "$R" worktree remove --force "$W/lw-wj"
run slots bash "$M/kind-first.sh" slots crypto $OLD $NEW || die slots
for l in $OLD; do d=$(git -C "$R" diff "$(cat "$W/tip0-$l")" "refs/heads/lib/$l" -- "libs/$l" | grep '^[-+][^-+]'); g=$(echo "$d" | grep -c '^-'); s=$(echo "$d" | grep -c sha256); a=$(echo "$d" | grep -c '^+')
    [ "$g" = 0 ] && [ "$s" = 0 ] && [ "$a" -gt 0 ] && ok "$l: $a slot lines added, none of SHA-256's changed or gone" || bad "$l: slots: $g gone, $s of SHA-256"; done
run host bash "$M/kind-first.sh" host crypto $OLD $NEW || die host
cat "$W/u/first-crypto/host/libs.ads"; grep -q sha256 "$W/u/first-crypto/host/libs.ads" && bad "a SHA-256 configuration in the joint run" || ok "the joint run holds no SHA-256 configuration"
T=$(sed -n 's/^T=//p' "$W/u/first-crypto/vars.sh")
refused recorded-by-name "adapter_mbedtls_sha256 has a stored record" bash -c "python3 -I '$M/kinds.py' first '$T' crypto adapter_mbedtls_chachapoly,adapter_mbedtls_sha256 || exit 2"
Z=$(printf '0%.0s' {1..64}); refused other-crate-version "is a crate" bash "$M/update.sh" update orion "$Z" --name orion-0.18.2 --to compare
rm -rf "${W:?}/u/orion"; git -C "$R" worktree prune; git -C "$R" update-ref -d refs/work/update/orion 2>/dev/null
mkdir -p "$W/u/orion"; echo "PIN=${PINS[orion]}" > "$W/u/orion/vars.sh"; refused pin-of-a-stopped-attempt "is a crate" bash "$M/update.sh" update orion "$Z" --name orion-0.18.2 --to compare
rm -rf "${W:?}/u/orion"; git -C "$R" worktree prune; git -C "$R" update-ref -d refs/work/update/orion 2>/dev/null
mv "$W/u/first-crypto" "$W/u/keep-first"; refused every-one-recorded "every configuration of crypto has a record" bash "$M/kind-first.sh" slots crypto wjcryptlib; rm -rf "${W:?}/u/first-crypto"; mv "$W/u/keep-first" "$W/u/first-crypto"
bash "$M/kind-first.sh" boards crypto --max-writes 0 > "$W/plan0.log" 2>&1; N=$(sed -n 's/.*up to \([0-9]*\) writes.*/\1/p' "$W/plan0.log" | head -n 1); echo "plan: $N writes"; [ "${N:-0}" -gt 0 ] || die "no plan"
run boards bash "$M/kind-first.sh" boards crypto --max-writes "$N" || die boards
grep -c . "$W/calls"; c0=$(calls)
for l in $OLD $NEW; do cmd=update; [ $l = cifra ] && cmd=add; n=(); [ "${NAMES[$l]}" = $l ] || n=(--name "${NAMES[$l]}"); to=(--to writers); [ $l = orion ] || [ $l = cifra ] && to=()
    run "$l-compare" bash "$M/update.sh" $cmd $l "${PINS[$l]}" "${n[@]}" --to compare || { bad "$l compare"; continue; }
    cat "$W/u/$l/host/kinds-differ.txt"; grep -q sha256 "$W/u/$l/host/kinds-differ.txt" && bad "$l: SHA-256 would be measured again"
    run "$l-take" bash "$M/kind-first.sh" take crypto $l || { bad "$l take"; continue; }
    [ $l != orion ] || git -C "$R" worktree add -q "$W/rolls/lib_$l" "lib/$l"   # a library that is updated has its roll worktree already
    run "$l-end" bash "$M/update.sh" $cmd $l "${PINS[$l]}" "${n[@]}" "${to[@]}" || { bad "$l end"; continue; }
    tip=refs/work/update/$l; git -C "$R" rev-parse -q --verify "$tip" >/dev/null || tip=refs/heads/lib/$l
    git -C "$R" diff --name-status "$(cat "$W/tip0-$l")" "$tip" -- "libs/$l" > "$W/$l.changed"; grep -v '^A' "$W/$l.changed" | cut -c1-150
    if [ $cmd = update ]; then x=$(git -C "$R" diff --name-only "$(cat "$W/tip0-$l")" "$tip" -- "libs/$l" | grep -E 'configs/[^/]*sha256[^/]*/' ); [ -z "$x" ] && ok "$l: no file of a SHA-256 configuration touched; $(grep -c '/records/' "$W/$l.changed") record and $(grep -c '/results/' "$W/$l.changed") result files new" || bad "$l: SHA-256 touched: $(echo "$x" | head -n 3 | paste -sd' ')"; fi
    [ -f "$W/u/$l/roll/results.tsv" ] && echo "$l roll: $(grep -c $'\tMATCH\t' "$W/u/$l/roll/results.tsv") MATCH of $(grep -c . "$W/u/$l/roll/results.tsv")"
done
[ "$(calls)" = "$c0" ] && ok "no board call after the joint run ($c0)" || bad "calls $c0 -> $(calls)"
echo "joint37: $nbad bad"
