#!/bin/bash
# Test of verifyline.py (2026-12-09, the reviewer's condition after tools-v1.4's first proof run, where every stress
# record was "not checked"): a record's line found in both forms ("<dir>/<name>: " and verify-build.sh's bare
# "<name>: "), a DIFFERS found as DIFFERS, each record its own line, a record without a line not found; two series of
# one group get two log files. The sample lines are from that run's surviving log. No build.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/vl.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
cat > $W/log <<'L'
rp2350-rb-stress-block-20261204T000332Z: MATCH  1 bundle(s) (boot stub and every image at its address) and 41 images: the same flash bytes and addresses; ELF file differs outside the flashed bytes: 41 of them  (this tree, record made at 3bf74e78e6c2, verified-libs/toolchain:2026-11-13)
  build kept in /tmp/vl-verify.x
rp2350-rb-stress-dma-20261204T000904Z: MATCH  1 bundle(s) (boot stub and every image at its address) and 41 images: the same flash bytes and addresses; ELF file differs outside the flashed bytes: 41 of them  (this tree, record made at 3bf74e78e6c2, verified-libs/toolchain:2026-11-13)  (the same build as rp2350-rb-stress-block-20261204T000332Z)
stm32h723-rb-stress-single-20990101T000000Z: DIFFERS  record ecac, rebuilt 1c1f  (this tree, record made at 3fd09d80f9c2, verified-libs/toolchain:2026-11-13)
  bundle 0: sha256
nrf5340/adapter_x: MATCH  8 images  (this tree, records made at 4032f809fd8d, verified-libs/toolchain:2026-11-13)
L
v() { python3 -I -B $H/verifyline.py $W/log "$1"; }
[ "$(v records/stress/2026-12-03-two-core/rp2350-rb-stress-block-20261204T000332Z.json | cut -d' ' -f1-2)" = "rp2350-rb-stress-block-20261204T000332Z: MATCH" ] \
  && ok "the bare record name (verify-build.sh)" || bad "bare name"
[ "$(v records/stress/2026-12-03-two-core/rp2350-rb-stress-dma-20261204T000904Z.json | cut -d' ' -f1)" = "rp2350-rb-stress-dma-20261204T000904Z:" ] \
  && ok "each record its own line (the same build's second record)" || bad "second record"
[ "$(v records/stress/2026-12-02/stm32h723-rb-stress-single-20990101T000000Z.json | cut -d' ' -f2)" = "DIFFERS" ] \
  && ok "a DIFFERS is found as DIFFERS" || bad "DIFFERS"
[ "$(v records/bench-v2/nrf5340/adapter_x.json | cut -d' ' -f1-2)" = "nrf5340/adapter_x: MATCH" ] && ok "<dir>/<name> (oneverify.sh)" || bad "dir/name"
v records/stress/2026-12-02/stm32g0b1-rb-stress-single-20990101T000000Z.json >/dev/null && bad "a missing record found" \
  || ok "a record without a line: not found (not checked)"
v records/bench-v2/nrf5340/adapter.json >/dev/null && bad "a prefix of a name taken" || ok "a name's prefix is not a match"
# two boards' records of one name with different verdicts (the rehearsal of 2026-12-14: until then the bare name was
# taken after any path, so every board's record got the first board's line); and timersverify.sh's longer path
printf '%s\n' "nrf5340/adapter_y: DIFFERS  flash bytes differ" "samd20/adapter_y: MATCH  8 images" "400/rp2350/adapter_z: MATCH  1 image" > $W/log2
w() { python3 -I -B $H/verifyline.py $W/log2 "$1"; }
[ "$(w records/pools/samd20/adapter_y.json | cut -d' ' -f1-2)" = "samd20/adapter_y: MATCH" ] && ok "a board's record its own board's line, not the first board's" || bad "another board's line taken: '$(w records/pools/samd20/adapter_y.json)'"
[ "$(w records/pools/nrf5340/adapter_y.json | cut -d' ' -f1-2)" = "nrf5340/adapter_y: DIFFERS" ] && ok "the other board's DIFFERS stays its own" || bad "nrf5340"
w records/pools/stm32g474/adapter_y.json >/dev/null && bad "a board without a line got another board's" || ok "a board without a line: not found"
[ "$(w records/timers-isr/400/rp2350/adapter_z.json | cut -d' ' -f1-2)" = "400/rp2350/adapter_z: MATCH" ] && ok "<dir>/<name> after a longer path (timersverify.sh)" || bad "longer path"
a=$(python3 -I -B $H/verifyline.py --log /w stress/2026-12-02 records/stress); b=$(python3 -I -B $H/verifyline.py --log /w stress/2026-12-03-two-core records/stress)
[ "$a" != "$b" ] && ok "two series of one group: two log files ($(basename $a), $(basename $b))" || bad "one log for two series"
# the verdict first and alone, the rest under it (tools-v1.21.39): joined to one line, so that the ledger's ELF column reads as before
cat > $W/log3 <<'L'
a library branch's checkout: something before
crypto-2026-12-22/nrf5340: MATCH
  8 images  (this tree, records made at 0123456789ab, verified-libs/toolchain:2026-12-02)
  note: the ELF file differs at placements [0, 4]; the flash bytes are the same, and they decide
  note: ground: ledger: MATCH at 0123456789ab (tools-v1.21.35)
  kept: /tmp/vl-x
crypto-2026-12-22/samd20: MATCH
  8 images  (this tree)
crypto-2026-12-22/rp2350: DIFFERS
  placement 4: flash bytes differ (record 00, rebuilt 11)
  (this tree)
L
x() { python3 -I -B $H/verifyline.py $W/log3 "libs/l/crypto/l/configs/c/records/crypto-2026-12-22/$1.json"; }
[ "$(x nrf5340)" = "crypto-2026-12-22/nrf5340: MATCH  8 images  (this tree, records made at 0123456789ab, verified-libs/toolchain:2026-12-02); note: the ELF file differs at placements [0, 4]; the flash bytes are the same, and they decide; note: ground: ledger: MATCH at 0123456789ab (tools-v1.21.35)" ] \
  && ok "the new form: the verdict and the lines under it as one, without the kept build" || bad "new form: '$(x nrf5340)'"
[ "$(x samd20)" = "crypto-2026-12-22/samd20: MATCH  8 images  (this tree)" ] && ok "the new form: no note" || bad "new form, no note: '$(x samd20)'"
case "$(x rp2350)" in *": DIFFERS  placement 4: flash bytes differ"*) ok "the new form: DIFFERS with its reason" ;; *) bad "new form, DIFFERS: '$(x rp2350)'" ;; esac
exit $fail
