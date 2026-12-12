#!/bin/bash
# Test of ledger.py: a passed check's MATCH lines go to their units' ledger.tsv with the two facts; a record that
# stays at its earlier tag gets none; a DIFFERS refuses.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/led.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
mkdir -p $W/wt/libs/x/k/u/files/records/k/b1 $W/wt/libs/x/common/files/records/k/b2
echo '{"image_sha256": "aa", "bench_commit": "1234567890abcdef"}' > $W/wt/libs/x/k/u/files/records/k/b1/a.json
echo '{"images_sha256": "bb", "source_commit": "fedcba0987654321"}' > $W/wt/libs/x/common/files/records/k/b2/c.json
printf 'records/k/b1/a.json\tMATCH\tb1/a: MATCH ...; ELF file differs (flash bytes the same)\nrecords/k/b2/c.json\tMATCH\tb2/c: MATCH\n' > $W/r.tsv
python3 -I -B $H/ledger.py $W/wt $W/r.tsv 0123456789abcdef tools-v1.0 42 >/dev/null || bad "ledger of a pass"
l=$(tail -n 1 $W/wt/libs/x/k/u/ledger.tsv)
[ "$(cut -f1-8 <<<"$l")" = "$(printf 'records/k/b1/a.json\taa\t1234567890ab\t0123456789ab\ttools-v1.0\tMATCH\tdiffers\t42')" ] && ok "a unit's line: the two facts, tools, ELF" || bad "unit line: $l"
[ "$(tail -n 1 $W/wt/libs/x/common/ledger.tsv | cut -f2,3,7)" = "$(printf 'bb\tfedcba098765\tsame')" ] && ok "a common unit's line" || bad "common line"
# a stress record (2026-12-09): its checksum is its bundles' (the flashed bytes and addresses)
mkdir -p $W/wt/libs/x/k/u/files/records/stress/d1
echo '{"fw_sha256": "f", "source_commit": "abcdef0123456789", "images": {"bundles": [{"sha256": "b0"}, {"sha256": "b1"}], "libs": {}}}' \
    > $W/wt/libs/x/k/u/files/records/stress/d1/s.json
printf 'records/stress/d1/s.json\tMATCH\td1/s: MATCH 2 bundle(s) ...; ELF file differs outside the flashed bytes: 3 of them\n' > $W/r3.tsv
python3 -I -B $H/ledger.py $W/wt $W/r3.tsv 0123456789abcdef tools-v1.4 7 >/dev/null \
  && [ "$(tail -n 1 $W/wt/libs/x/k/u/ledger.tsv | cut -f1,2,3,7)" = "$(printf 'records/stress/d1/s.json\tb0,b1\tabcdef012345\tdiffers')" ] \
  && ok "a stress record's line: its bundles' checksums" || bad "stress line: $(tail -n 1 $W/wt/libs/x/k/u/ledger.tsv)"
# tools-v1.17: a campaign's record placed under a configuration, named by its path from the tree's root
mkdir -p $W/wt/libs/x/k/u/configs/c1/records/overnight-1
echo '{"fw_sha256": "f", "source_commit": "1111222233334444", "images": {"bundles": [{"sha256": "cc"}], "libs": {}}}' \
    > $W/wt/libs/x/k/u/configs/c1/records/overnight-1/r.json
printf 'libs/x/k/u/configs/c1/records/overnight-1/r.json\tMATCH\tr: MATCH 1 bundle(s)\n' > $W/r5.tsv
python3 -I -B $H/ledger.py $W/wt $W/r5.tsv 0123456789abcdef tools-v1.17 9 >/dev/null \
  && [ "$(tail -n 1 $W/wt/libs/x/k/u/ledger.tsv | cut -f1,2,3,5)" = "$(printf 'libs/x/k/u/configs/c1/records/overnight-1/r.json\tcc\t111122223333\ttools-v1.17')" ] \
  && ok "a record under a configuration: its unit's ledger" || bad "configs record line: $(tail -n 1 $W/wt/libs/x/k/u/ledger.tsv)"
printf 'libs/x/k/u/configs/c1/records/overnight-1/none.json\tMATCH\tx\n' > $W/r6.tsv
python3 -I -B $H/ledger.py $W/wt $W/r6.tsv 0123456789abcdef tools-v1.17 9 >/dev/null 2>&1 && bad "a missing configs record taken" || ok "a missing record under a configuration refused"
# the owner's rule of 2026-12-12: a record that stays at its earlier tag gets no new line, and the check still passes
n0=$(grep -c . $W/wt/libs/x/k/u/ledger.tsv)
printf 'records/k/b1/a.json\tstays\tstays at tools-v1.0; b1/a: DIFFERS\nrecords/k/b2/c.json\tMATCH\tb2/c: MATCH\n' > $W/r4.tsv
python3 -I -B $H/ledger.py $W/wt $W/r4.tsv 0123456789abcdef tools-v1.5 3 >/dev/null \
  && [ "$(grep -c . $W/wt/libs/x/k/u/ledger.tsv)" = "$n0" ] && [ "$(tail -n 1 $W/wt/libs/x/common/ledger.tsv | cut -f5)" = tools-v1.5 ] \
  && ok "a record that stays: no new line, the check passes, the others get theirs" || bad "stays: $(tail -n 2 $W/wt/libs/x/k/u/ledger.tsv)"
printf 'records/k/b1/a.json\tDIFFERS\tx\n' > $W/r2.tsv
python3 -I -B $H/ledger.py $W/wt $W/r2.tsv 0123 tools-v1.0 1 >/dev/null 2>&1 && bad "DIFFERS taken" || ok "a DIFFERS refuses"
exit $fail
