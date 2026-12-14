#!/bin/bash
# Test of readinv.py on a made-up built tree: an image whose objects read only tools' and its own library's files
# passes; one that reads another library's file is a cross read (exit 1); a read of a place no part owns fails too.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/ri.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
mkdir -p $W/t/kinds/crc $W/x/libs/x/crc/x/files/kinds/crc $W/x/libs/x/crc/x/files/records/crc/rp2350 $W/y/libs/y/crc/y/files/kinds/crc
printf 'k\n' > $W/t/kinds/crc/crc.h; printf 'x\n' > $W/x/libs/x/crc/x/files/kinds/crc/adapter_x.c; printf 'y\n' > $W/y/libs/y/crc/y/files/kinds/crc/y.h
printf '{}\n' > $W/x/libs/x/crc/x/files/records/crc/rp2350/adapter_x.json
B=$W/built/kinds/crc/build/one/rp2350; mkdir -p $B/one/adapter_x-p0-0x10000 $B/o
printf 'build/one/objs.a(adapter_x.o)\n' > $B/one/adapter_x-p0-0x10000/fw.map
printf '/work/kinds/crc/build/one/rp2350/o/adapter_x.o: /work/kinds/crc/adapter_x.c /work/kinds/crc/crc.h /usr/include/stdint.h\n' > $B/o/adapter_x.d
run() { python3 -I -B $H/readinv.py $W/built -- tools=$W/t lib/x=$W/x lib/y=$W/y; }
run >/dev/null && ok "own and tools' reads only: passes" || bad "own reads"
printf '/work/kinds/crc/build/one/rp2350/o/adapter_x.o: /work/kinds/crc/adapter_x.c /work/kinds/crc/y.h\n' > $B/o/adapter_x.d
run | grep -q 'cross read: an image of lib/x reads /work/kinds/crc/y.h (lib/y)' && ! run >/dev/null && ok "another library's file: a cross read, exit 1" || bad "cross read"
printf '/work/kinds/crc/build/one/rp2350/o/adapter_x.o: /work/kinds/crc/adapter_x.c /elsewhere/z.h\n' > $B/o/adapter_x.d
run | grep -q 'unplaced read: /elsewhere/z.h' && ! run >/dev/null && ok "a read no part owns: unplaced, exit 1" || bad "unplaced"
# a kept build of a series without a read inventory (the stress tests, not built with -MD; 2026-12-09): reported as
# such and not a failure; a build of no known series at all still fails (no image)
mkdir -p $W/s/firmware/nrf5340-rb-stress/build && printf '{}\n' > $W/s/firmware/nrf5340-rb-stress/build/bundle.json
python3 -I -B $H/readinv.py $W/s -- tools=$W/t lib/x=$W/x > $W/s.out; rc=$?
[ $rc = 0 ] && grep -q 'no read inventory for this series (not built with -MD): the ISR stress test' $W/s.out \
  && grep -q '1 builds of a series without a read inventory' $W/s.out && ok "a stress build: no read inventory, said so, exit 0" || bad "stress build (rc $rc)"
mkdir -p $W/e/firmware/other/build
python3 -I -B $H/readinv.py $W/e -- tools=$W/t lib/x=$W/x >/dev/null && bad "no image at all taken" || ok "no image of any series: exit 1 as before"
printf '/work/kinds/crc/build/one/rp2350/o/adapter_x.o: /work/kinds/crc/adapter_x.c /work/kinds/crc/y.h\n' > $B/o/adapter_x.d
python3 -I -B $H/readinv.py $W/built $W/s -- tools=$W/t lib/x=$W/x lib/y=$W/y >/dev/null && bad "a cross read beside a stress build taken" \
  || ok "a cross read beside a stress build: still exit 1"
exit $fail
