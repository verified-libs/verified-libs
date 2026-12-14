#!/bin/bash
# Test of linescan.py: a tools line that names a library's file, pin or generated directory is a finding; the
# library's own line is not; a line ownership.tsv allows is printed as allowed; a docstring's text is not read.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/ls.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
mkdir -p $W/t/kinds/crc/bench $W/t/lab/tools/model $W/x/libs/x/crc/x/files/kinds/crc $W/x/libs/x/crc/x/frag/kinds/crc/bench $W/x/libs/x/crc/x/frag/kinds/crc
cp $H/linescan.py $H/ownership.py $W/t/lab/tools/model/
printf 'script\tkinds/crc/bench/onecrc.py\tkinds/crc\tkinds/crc/libs.lock\nallow\tkinds/crc/bench/onecrc.py\tALLOWED\twhy\n' > $W/t/lab/tools/model/ownership.tsv
printf '000010\tOWN_C = [\n000030\t]\n000040\t"""doc names adapter_x.c\n000050\t"""\n' > $W/t/kinds/crc/bench/onecrc.py.tools
printf '000020\t    "adapter_x.c",\n' > $W/x/libs/x/crc/x/frag/kinds/crc/bench/onecrc.py
printf 'x\n' > $W/x/libs/x/crc/x/files/kinds/crc/adapter_x.c
printf '000010\tx https://e.invalid/x.git 0123 /*\n' > $W/x/libs/x/crc/x/frag/kinds/crc/libs.lock
run() { python3 -I -B $W/t/lab/tools/model/linescan.py tools=$W/t lib/x=$W/x; }
run >/dev/null && ok "a library's own line naming its file: no finding; a docstring: not read" || bad "own line"
printf '000025\t    f"{LIBS}/x/src/a.c",\n' >> $W/t/kinds/crc/bench/onecrc.py.tools; sort -o $W/t/kinds/crc/bench/onecrc.py.tools $W/t/kinds/crc/bench/onecrc.py.tools
run | grep -q 'FINDING.*pin x of lib/x' && ok "a tools line naming a library's pin: finding" || bad "pin finding"
sed -i 's|f"{LIBS}/x/src/a.c",|f"{LIBS}/x/src/a.c",  # ALLOWED|' $W/t/kinds/crc/bench/onecrc.py.tools
run | grep -q 'allowed (why)' && run >/dev/null && ok "an allowed line: printed, no finding" || bad "allowed"
exit $fail
