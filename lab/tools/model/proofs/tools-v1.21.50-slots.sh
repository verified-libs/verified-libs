#!/bin/bash
# tools-v1.21.50: kinds/timers/bench/build.py checks a bundle's slots (check_slots) and takes an image's own slot size from isr-slots.txt's fifth
# column. Two proofs, run once on 2026-12-29; not a test of the kind's harness. No board.
# (1) Every image of the timers kind as before: the concurrency bundles 400 and 401 and the cost series on six boards, built from release-57's
#     libraries on tools-v1.21.48 and on this commit: 467 images, the flash bytes of all 467 identical.
# (2) Three wrong slot tables, each built once with bench/onebuild.sh (nrf5340, bundle 400): the script below, on a tree of this commit (./base50).
#     Each ended the build, exit 1, with check_slots' own words:
#       overlap         adapter_equeue: slot 0x4e000 begins before 0x51000, the end of adapter_timeout (isr-slots.txt)
#       past the flash  adapter_equeue: slot 0xfe000, 16384 bytes, runs past the end of flash 0x100000 (isr-slots.txt)
#       off the units   adapter_equeue: slot 0x51800, 16384 bytes: not on units of 4096 bytes (isr-slots.txt)
set -u; O=$HOME/vl-scratch/tadd; cd "$O" || exit 1; export LIBS=$O/libs; L=$O/neg50.log; : > "$L"
set -a; . <(git -C ~/vl-dev/newmodel show refs/heads/lab:lab/model/host-env.sh); set +a
[ ! -e neg50 ] || { echo "neg50 is there"; exit 1; }
mkdir neg50; git -C base50 archive HEAD | tar -x -C neg50; ( cd neg50 && git init -q && git add -A -f . && git -c user.name=t -c user.email=t@t -c core.hooksPath=/dev/null commit -qm t )
S=neg50/kinds/timers/isr-slots.txt; cp "$S" neg50.slots
exec 9>>"$VL_HOST_LOCK"; flock -w 20000 9 || { echo "no lock"; exit 1; }
last=$(awk '!/^#/ && $2=="nrf5340" && $3==400 {print $4, $1}' neg50.slots | sort | tail -n 1); a=${last#* }; prev=$(awk '!/^#/ && $2=="nrf5340" && $3==400 {print $4}' neg50.slots | sort | tail -n 2 | head -n 1)
try() { # NAME NEWBASE WORDS
  awk -v a="$a" -v b="$2" '!/^#/ && $1==a && $2=="nrf5340" && $3==400 {sub($4, b)} {print}' neg50.slots > "$S"
  echo "== $1: $a $3 (was ${last% *}, now $2)"; diff neg50.slots "$S"
  ( cd neg50/kinds/timers && timeout 1800 bash bench/onebuild.sh nrf5340 ) > neg50.one 2>&1; rc=$?; grep "isr-slots.txt)" neg50.one | tail -n 1; echo "rc $rc"
  if [ $rc != 0 ] && grep "isr-slots.txt)" neg50.one | grep -q "$4"; then echo "stopped as expected"; else echo "NOT AS EXPECTED"; tail -n 5 neg50.one; fi; }
{ try overlap "$(printf '0x%08x' $((prev + 4096)))" "one unit after the slot before it begins" "begins before"
  try past-the-flash 0x000fe000 "8 KB before the end of the flash" "runs past the end"
  try off-the-units "$(printf '0x%08x' $((${last% *} + 2048)))" "2 KB off" "not on units"; } >> "$L" 2>&1
cat "$L"
