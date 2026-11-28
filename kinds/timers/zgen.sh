#!/bin/sh
# The headers a Zephyr build would generate, made by Zephyr's own scripts
# (scripts/build at the pin of libs.lock) from its headers, for the timers
# kind's Zephyr configurations: the system call list and wrappers
# (parse_syscalls.py, gen_syscalls.py) and the kernel object enums
# (gen_kobject_list.py, run with the stand-ins of shims/zephyr/py). Runs inside
# the toolchain image. Usage: sh zgen.sh LIBS OUT
set -eu
Z=$1/zephyr; OUT=$2; K=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT/include/zephyr/syscalls"
cd "$OUT"
python3 -I "$Z/scripts/build/parse_syscalls.py" -i "$Z/include" -j syscalls.json -t tagged.json
python3 -I "$Z/scripts/build/gen_syscalls.py" -i syscalls.json -d syscall_dispatch.c -l include/zephyr/syscall_list.h -o include/zephyr/syscalls
python3 -I -c "import runpy, sys; sys.path.insert(0, sys.argv[1]); sys.argv = sys.argv[2:]; runpy.run_path(sys.argv[0], run_name='__main__')" \
    "$K/shims/zephyr/py" "$Z/scripts/build/gen_kobject_list.py" \
    -K include/zephyr/kobj-types-enum.h -S include/zephyr/otype-to-str.h -Z include/zephyr/otype-to-size.h \
    -V include/zephyr/driver-validation.h -i tagged.json
# heap_constants.h: in a Zephyr build, sizes of the heap's structs read from a compiled object
# (gen_offset_header.py, lib/heap/heap_constants.c). The timeout code uses no heap: the header is
# written empty, so that a use of its constants fails to compile rather than take a made-up size.
printf '/* empty: no heap in the timers kind (zgen.sh) */\n#pragma once\n' > include/zephyr/heap_constants.h
