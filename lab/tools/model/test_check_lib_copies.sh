#!/bin/bash
# Test of check-lib.sh's part for the configurations' copies of the shared records (lab/tools/model/shared_copies.py):
# a timers-sizes and a crc-sizes copy passed from a branch's part get their series (listing.sh: timers, crc-sizes), the
# series their verify script (check-lib.sh's table: costverify.sh, crcsizecheck.sh), and the line each script prints
# for them is the one verifyline.py finds; a size-extract and a campaign copy are listed as "copies" (no image
# checksum); a directory of no known form stays "unknown". No build: the scripts' runs are the rehearsal's.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/tclc.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
B=$W/part
for p in libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32g474.json \
         libs/zlib/crc/zlib/configs/zlib-crc32/records/crc-sizes/m4.json \
         libs/lwrb/rb/lwrb/configs/lwrb/records/size-extract-20261130/stm32g474.json \
         libs/lwrb/rb/lwrb/configs/lwrb/records/campaign-20261122/nucleo-g474re.json \
         libs/lwrb/rb/lwrb/configs/lwrb/records/mystery/x.json; do
    mkdir -p "$B/$(dirname "$p")" && echo '{}' > "$B/$p"
done
L=$(bash "$H/listing.sh" "$B")
want() { grep -qP "^$1\t$2\t$3$" <<<"$L" && ok "$4" || bad "$4: $(grep -F "$3" <<<"$L")"; }
want timers libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32g474.json "a timers-sizes copy: series timers, its configuration's group"
want crc-sizes libs/zlib/crc/zlib/configs/zlib-crc32/records libs/zlib/crc/zlib/configs/zlib-crc32/records/crc-sizes/m4.json "a crc-sizes copy: series crc-sizes"
want copies libs/lwrb/rb/lwrb/configs/lwrb/records libs/lwrb/rb/lwrb/configs/lwrb/records/size-extract-20261130/stm32g474.json "a size-extract copy: series copies"
want copies libs/lwrb/rb/lwrb/configs/lwrb/records libs/lwrb/rb/lwrb/configs/lwrb/records/campaign-20261122/nucleo-g474re.json "a campaign copy: series copies"
want unknown:mystery libs/lwrb/rb/lwrb/configs/lwrb/records libs/lwrb/rb/lwrb/configs/lwrb/records/mystery/x.json "a directory of no known form: unknown"
# check-lib.sh's table: from tools-v1.21.28 the kinds' descriptors (kinds.py registry verify), as check-lib.sh reads it
reg=$(python3 -I -B "$H/kinds.py" registry verify)
grep -qP '^timers\tkinds/timers/bench/costverify.sh\t' <<<"$reg" && grep -qP '^crc-sizes\tkinds/crc/bench/crcsizecheck.sh\t' <<<"$reg" \
    && grep -q 'kinds.py" registry verify' "$H/check-lib.sh" \
    && ok "check-lib.sh's table: timers -> costverify.sh, crc-sizes -> crcsizecheck.sh" || bad "check-lib.sh's table"
# the lines the two scripts print for such copies (costverify.sh: "<config>/sizes/<board>: ..."; crcsizecheck.sh:
# "<config>/crc-sizes/<core>: ..."), and one of another configuration's, which must not be taken
printf '%s\n' "zlib-crc32-ram/crc-sizes/m4: DIFFERS  (zlib_crc32 O2/Os)" "zlib-crc32/crc-sizes/m4: MATCH  zlib_crc32 O2/Os" \
    "contiki/sizes/stm32g474: MATCH  its configuration (adapter_contiki) (a configuration's copy)  (this tree)" > $W/log
l=$(python3 -I -B "$H/verifyline.py" $W/log libs/zlib/crc/zlib/configs/zlib-crc32/records/crc-sizes/m4.json)
[ "$l" = "zlib-crc32/crc-sizes/m4: MATCH  zlib_crc32 O2/Os" ] && ok "verifyline: the crc-sizes copy's own line" || bad "verifyline crc-sizes: '$l'"
l=$(python3 -I -B "$H/verifyline.py" $W/log libs/contiki-ng/timers/contiki-ctimer/configs/contiki/records/timers-sizes/stm32g474.json)
case $l in "contiki/sizes/stm32g474: MATCH"*) ok "verifyline: the timers-sizes copy's line" ;; *) bad "verifyline timers-sizes: '$l'" ;; esac
exit $fail
