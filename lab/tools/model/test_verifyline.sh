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
a=$(python3 -I -B $H/verifyline.py --log /w stress/2026-12-02 records/stress); b=$(python3 -I -B $H/verifyline.py --log /w stress/2026-12-03-two-core records/stress)
[ "$a" != "$b" ] && ok "two series of one group: two log files ($(basename $a), $(basename $b))" || bad "one log for two series"
exit $fail
