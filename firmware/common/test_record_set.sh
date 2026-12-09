#!/bin/bash
# test_record_set.sh: the record-set guard (record_set.py; tools-v1.4.2) and its use in the three campaign scripts
# (overnight.sh, overnight_xcore.sh, ../rb-mp-stress/campaign.sh): their guard block run alone with the settings of a
# case, no board, no build. Usage: bash test_record_set.sh   exit 0: as expected
set -uo pipefail
cd "$(dirname "$0")"
fails=0
case_() {   # NAME WANT(0|2) SCRIPT ENV...
    local name=$1 want=$2 s=$3; shift 3
    local blk; blk=$(sed -n '/^# RECORD_SET=1/,/^fi$/p' "$s")
    [ -n "$blk" ] || { echo "FAIL $name: no guard in $s"; fails=$((fails + 1)); return; }
    (cd "$(dirname "$s")" && env -i PATH="$PATH" "$@" bash -c "$blk" >/dev/null 2>&1); local rc=$?
    if [ "$rc" = "$want" ]; then echo "ok   $name"; else echo "FAIL $name (exit $rc, want $want)"; fails=$((fails + 1)); fi
}
O=../nrf5340-rb-stress/overnight.sh; X=../nrf5340-rb-stress/overnight_xcore.sh; M=../rb-mp-stress/campaign.sh
case_ "isr: no LIBS (every library's image): refused" 2 $O
case_ "isr: LIBS without LIBS_BUNDLE: refused" 2 $O LIBS=42 PER_LIB=1
case_ "isr: a bundle with an unnamed library: refused" 2 $O LIBS=42 PER_LIB=1 LIBS_BUNDLE=1 BUNDLE_LIBS=35,42,43,44
case_ "isr: the bundle's libraries named (RECORD_LIBS): starts" 0 $O LIBS=42 PER_LIB=1 LIBS_BUNDLE=1 BUNDLE_LIBS=35,42,43,44 RECORD_LIBS=42,43,44
case_ "isr: LIBS as the bundle, the control and mutants beside it: starts" 0 $O LIBS=1,35,36 PER_LIB=1 LIBS_BUNDLE=1
case_ "isr: IMAGES=combined: refused" 2 $O LIBS=42 PER_LIB=1 LIBS_BUNDLE=1 IMAGES=combined
case_ "isr: RECORD_SET=0: starts" 0 $O RECORD_SET=0
case_ "isr: a dry listing: not checked" 0 $O DRY_LIST=1
case_ "two-core copy: XCORE=1 (every library's image): refused" 2 $X LIBS=0 PER_LIB=1 LIBS_BUNDLE=1 XCORE=1
case_ "two-core copy: a named bundle: starts" 0 $X LIBS=0,1 PER_LIB=1 LIBS_BUNDLE=1
case_ "mp: the default combined image: refused" 2 $M PL_ARGS="IMAGES=combined" LIBS=9
case_ "mp: OWN's bundle with an unnamed library: refused" 2 $M PL_ARGS="IMAGES=per_lib" LIBS=9 BUNDLE_LIBS=7,9,10
case_ "mp: OWN's bundle named: starts" 0 $M PL_ARGS="IMAGES=per_lib" LIBS=9 BUNDLE_LIBS=7,9,10 RECORD_LIBS=9,10
case_ "mp: RECORD_SET=0: starts" 0 $M RECORD_SET=0 PL_ARGS="IMAGES=combined"
# the tools' own indices are the decoders' and main.c's
python3 - <<'PY' && echo "ok   the tools' own indices: decode.py's control and mutants, main.c's MP control" || { echo "FAIL the tools' own indices"; exit 1; }
import re, sys
sys.path.insert(0, "../nrf5340-rb-stress"); import decode
sys.path.insert(0, "."); from record_set import TOOLS_OWN
isr = {i for i, n in enumerate(decode.LIBS) if n.startswith("broken") or n.startswith("mutant: ")}
mpsc = re.search(r"#define MP_IDX_MPSC \{([^}]*)\}", open("../rb-mp-stress/main.c").read()).group(1)
assert isr == TOOLS_OWN["isr"], (isr, TOOLS_OWN["isr"])
assert mpsc.split(",")[-1].split()[-1] == "7u" and TOOLS_OWN["mp"] == {7}
PY
[ $? = 0 ] || fails=$((fails + 1))
echo "$fails cases not as expected"
[ $fails = 0 ]
