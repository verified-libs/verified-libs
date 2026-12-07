#!/bin/bash
# Test of ledger.py: a passed check's MATCH lines go to their units' ledger.tsv with the two facts; a DIFFERS refuses.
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
printf 'records/k/b1/a.json\tDIFFERS\tx\n' > $W/r2.tsv
python3 -I -B $H/ledger.py $W/wt $W/r2.tsv 0123 tools-v1.0 1 >/dev/null 2>&1 && bad "DIFFERS taken" || ok "a DIFFERS refuses"
exit $fail
