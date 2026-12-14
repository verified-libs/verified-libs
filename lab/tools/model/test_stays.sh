#!/bin/bash
# Test of stays.py (the owner's rule of 2026-12-12: a record stays valid at the tools version it names): a record with
# MATCH lines gives the tag of its last one, in a unit's ledger or a common one; a record with no MATCH line (none, or
# only lines that are not MATCH) gives nothing, so check-lib.sh still fails it.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/stays.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
mkdir -p $W/parts/branch/libs/x/k/u $W/parts/branch/libs/x/common $W/parts/tools
h='# record\timage checksum\tmeasured with\trebuilds identical at\ttools\tflash bytes\tELF file\twall s\tdate\n'
printf "$h"'records/k/b/a.json\taa\tm\tc1\ttools-v1.2\tMATCH\tsame\t1\td\nrecords/k/b/a.json\taa\tm\tc2\ttools-v1.9\tMATCH\tsame\t1\td\nrecords/k/b/z.json\tzz\tm\tc1\ttools-v1.2\tDIFFERS\tsame\t1\td\n' \
    > $W/parts/branch/libs/x/k/u/ledger.tsv
printf "$h"'records/k/c/b.json\tbb\tm\tc1\ttools-v1.4\tMATCH\tsame\t1\td\n' > $W/parts/branch/libs/x/common/ledger.tsv
[ "$(python3 -I -B $H/stays.py $W/parts records/k/b/a.json)" = tools-v1.9 ] && ok "the last MATCH line's tag" || bad "last tag"
[ "$(python3 -I -B $H/stays.py $W/parts records/k/c/b.json)" = tools-v1.4 ] && ok "a common unit's ledger" || bad "common"
[ -z "$(python3 -I -B $H/stays.py $W/parts records/k/b/z.json)" ] && ok "only a line that is not MATCH: nothing (it fails)" || bad "not MATCH"
[ -z "$(python3 -I -B $H/stays.py $W/parts records/k/b/new.json)" ] && ok "no line at all: nothing (it fails)" || bad "no line"
echo "test_stays: $([ $fail = 0 ] && echo '4 of 4' || echo 'not as expected')"
exit $fail
