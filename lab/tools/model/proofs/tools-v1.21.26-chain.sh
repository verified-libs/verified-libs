#!/bin/bash
# (kept in proofs/ for the template runner to take over: the reviewer, 2026-12-20. Its inputs lie outside the repository:
# the saved runs' records-stage output, ~/vl-scratch/update/replay/out-<lib>, and step 2's sizes per configuration, s1/p3;
# the scratch bases are lib/app-timer and lib/crac without their update's records and results, app_timer with v0.9.0's back.)
# run.sh: the G1/G2 tag's proof (the reviewer, 2026-12-20): ONE chain of update.sh from the boards stage's saved output
# through place and writers (update.sh --from place --to writers), then the roll's merge and check (roll.sh: check-lib.sh,
# the ledger lines) by hand, for app_timer (timers, with sizes) and CRaC (CRC, with sizes), in a mirror clone of the
# repository that cannot push (no "private" remote, origin's push URL /dev/null), on scratch bases (lib/<lib> without its
# update's fixed records, copies and results). The boards' records: the replay's records-stage output of the saved real
# runs (~/vl-scratch/update/replay/out-<lib>), the sizes per configuration of proof 3 (s1/p3). Host only, under the host
# lock. Nothing of ~/vl-dev/newmodel is written.
set -u
E=$HOME/vl-scratch/update/e2e; R=$E/repo.git; S=$HOME/vl-scratch/update/s1; RP=$HOME/vl-scratch/update/replay
NEW=$HOME/vl-scratch/update/toolswt-a/lab/tools/model
source <(git -C "$R" show refs/heads/lab:lab/model/host-env.sh)
exec 8>"$VL_HOST_LOCK"; flock -w 14400 8 || { echo "no lock"; exit 2; }
FW="nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20"
setup() {   # LIB KIND MT PIN ADAPTERS
    local L=$1 K=$2 MTREE=$3 PIN=$4 ADS=$5 W=$E/u/$1
    rm -rf "$W"; mkdir -p "$W/host"
    for s in pin read host compare boards; do touch "$W/$s.done"; done
    MC=$(git -C "$MTREE" rev-parse HEAD)
    printf 'PIN=%s\nPINFULL=%s\nMC=%s\nT=%s\nADS=\n' "$PIN" "$PIN" "$MC" "$MTREE" > "$W/vars.sh"
    awk '$1=="tools"{print "tools",$3} $1=="lib"{print "lib/"$2,$3}' "$MTREE/RELEASE" > "$W/host/commits.txt"
    git -C "$R" show refs/heads/lab:lab/model/pushable.txt > "$W/host/pushable.txt"
    grep -qx "lib/$L" "$W/host/pushable.txt" || echo "lib/$L" >> "$W/host/pushable.txt"
    echo "$K $ADS" > "$W/host/kinds-differ.txt"
    for p in $FW; do LB=${p%:*} FB=${p#*:}
        O=$W/boards/$LB/records-$K; mkdir -p "$O"
        cp -a "$RP/out-$L/$LB/records" "$O/"
        rm -rf "$O/records/timers/sizes"
        if [ "$K" = timers ]; then mkdir -p "$O/records/timers-sizes/$FB"; cp "$S/p3/timers/$FB"/*.json "$O/records/timers-sizes/$FB/"; fi
    done
    if [ "$K" = crc ]; then mkdir -p "$W/kind-crc-shared/records/crc-sizes"; cp -a "$S/p3/crc/." "$W/kind-crc-shared/records/crc-sizes/"; fi
    git -C "$R" worktree add -q --detach "$W/wt" "refs/heads/lib/$L"
    git -C "$R" update-ref "refs/work/update/$L" "$(git -C "$R" rev-parse "refs/heads/lib/$L")"
}
for spec in "app-timer timers $RP/at 56f1c986d89f596b02b73d79a097d04d1386da73 adapter_app_timer,adapter_app_timer_cc,adapter_app_timer_fr,adapter_app_timer_rw" \
            "crac crc $RP/cr 2883217a993904140ec7a991ab601bab34b4a5a7 adapter_crac_crc32_lut256,adapter_crac_crc32_lut32,adapter_crac_crc32_lut16,adapter_crac_crc16_lut256,adapter_crac_crc16_lut32,adapter_crac_crc16_lut16,adapter_crac_crc8_lut256,adapter_crac_crc8_lut32,adapter_crac_crc8_lut16"; do
    set -- $spec; L=$1
    echo "=== $L: setup"; setup "$@"
    echo "=== $L: update.sh --from place --to writers"
    VL_REPO=$R VL_UPDATE_DIR=$E/u bash "$NEW/update.sh" update "$L" "$4" --from place --to writers > "$E/u/$L.out" 2>&1; rc=$?
    echo "$L: update.sh exit $rc ($(tail -n 1 "$E/u/$L.out"))"
    [ $rc = 0 ] || continue
    echo "=== $L: the roll's merge and check (roll.sh in the clone, tag tools-v1.21.26 of the clone only)"
    git -C "$R" rev-parse -q --verify refs/tags/tools-v1.21.26 >/dev/null || git -C "$R" tag tools-v1.21.26 refs/heads/tools
    U=$(git -C "$R" rev-parse "refs/work/update/$L")
    git -C "$R" update-ref "refs/heads/lib/$L" "$U"
    RW=$E/rw-$L; rm -rf "$RW"; git -C "$R" worktree add -q "$RW" "lib/$L"
    rm -rf "$E/u/$L-roll"; WORK=$E/u/$L-roll bash "$NEW/roll.sh" "$R" "$RW" tools-v1.21.26 > "$E/u/$L-roll.out" 2>&1; echo "$L: roll.sh exit $? ($(tail -n 1 "$E/u/$L-roll.out"))"
done
echo "run.sh done"
