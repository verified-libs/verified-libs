#!/bin/bash
# test-long-call.sh BOARD OUTDIR: long_call.h's counting on a Cortex-M0+ board (samd20, stm32g0b1) at every cycle around one and two wraps of its counter
# (test_long_call.c), run from the board's RAM; no flash write. By hand, when long_call.h or the compiler changes; the
# board's lock is taken. Built in the toolchain image. About 12 minutes. Exit 0: every length counted right.
set -euo pipefail
cd "$(dirname "$0")"; C=$PWD/../../../firmware/common; O=$(mkdir -p "$2" && cd "$2" && pwd)
case $1 in
samd20)    LB=sam-d20-xpro; CFG=(-c "adapter driver cmsis-dap; cmsis_dap_vid_pid 0x03eb 0x2111; cmsis_dap_backend hid" -f board/atmel_samd20_xplained_pro.cfg) ;;
stm32g0b1) LB=nucleo-g0b1re   # its probe by its serial number, lab/boards.conf
           CFG=(-f interface/stlink.cfg -c "adapter serial $(awk '$1 == "nucleo-g0b1re" {print $5}' ../../../lab/boards.conf); transport select hla_swd" -f target/stm32g0x.cfg) ;;
*) sed -n '2,6p' "$0"; exit 2 ;;
esac
IMG=$(sed -n 's/^IMG=//p' onebuild.sh)
cat > "$O/ram.ld" <<'L'
MEMORY { RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 24K  RES (rw) : ORIGIN = 0x20006000, LENGTH = 6K }
_estack = 0x20008000; _sramtext = 0; _eramtext = 0; _siramtext = 0;
SECTIONS {
  .isr_vector : { KEEP(*(.isr_vector)) } > RAM
  .text : { *(.text.bench_harness*) *(.text*) *(.rodata*) . = ALIGN(4); } > RAM
  .init_array : { __init_array_start = .; KEEP(*(.init_array*)) __init_array_end = .; } > RAM
  .data : { . = ALIGN(4); _sdata = .; *(.data*) . = ALIGN(4); _edata = .; } > RAM
  _sidata = _sdata;
  .bss (NOLOAD) : { . = ALIGN(4); _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } > RAM
  .results (NOLOAD) : { KEEP(*(.results)) } > RES
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) } }
L
podman run --rm --network none -v "$C":/c:ro -v "$PWD":/b:ro -v "$O":/o:Z "$IMG" sh -c "arm-none-eabi-gcc -mcpu=cortex-m0plus -mthumb -mfloat-abi=soft -std=gnu11 -O2 -Wall \
    -fno-tree-loop-distribute-patterns -I/c/$1 -I/b -nostartfiles --specs=nano.specs --specs=nosys.specs -Wl,--gc-sections -Wl,-n -T /o/ram.ld /b/test_long_call.c /c/$1/startup.c -o /o/t.elf && arm-none-eabi-nm -n /o/t.elf > /o/t.nm && arm-none-eabi-objcopy -O binary /o/t.elf /o/t.bin"
exec 9> "$HOME/vl-dev/$LB.lock"; flock -n 9 || { echo "$LB is in use"; exit 2; }
ocd() { timeout 60 openocd "${CFG[@]}" -c "$1" 2>&1; }
res=0x$(awk '$3 == "out" {print $1}' "$O/t.nm")
# the board's core as after its reset, the image in RAM, its table and stack; no flash command. Read back, not verify_image:
# that runs a checksum routine of OpenOCD's at the start of the RAM, over the image
ocd "init; reset halt; load_image $O/t.elf; dump_image $O/back.bin 0x20000000 $(stat -c %s "$O/t.bin"); mww $res 0 2; mww 0xE000ED08 0x20000000; reg sp [read_memory 0x20000000 32 1]; reg pc [read_memory 0x20000004 32 1]; reg xPSR 0x01000000; resume; shutdown" > "$O/start.log" || { tail -n 5 "$O/start.log"; exit 2; }
cmp "$O/t.bin" "$O/back.bin" || { echo "the RAM does not hold the image"; exit 2; }
echo "$(date -u +%T) started"; sleep "${WAIT:-720}"
ocd "init; echo \"WORDS [read_memory $res 32 $((8 + 2 * 560))]\"; shutdown" > "$O/read.log" || { tail -n 5 "$O/read.log"; exit 2; }
python3 -I - "$O/read.log" <<'P'
import sys
w = [int(x, 0) for x in next(l for l in open(sys.argv[1]) if l.startswith("WORDS ")).split()[1:]]
magic, done, hz, linear, *k0 = w[:7]; n = w[7]
print(f"done {done}, clock {hz} Hz, the loop's own cycles {k0}, short lengths on a line: {linear}")
if magic != 0x564C4C43 or done != 1 or linear != 1 or n != 560: sys.exit("test-long-call: NOT DONE or the loop is not regular")
bad = 0
for t in (0, 1):
    e = w[8 + t * n:8 + (t + 1) * n]; e = [x - (1 << 32) if x >> 31 else x for x in e]; run = []
    for i, x in enumerate(e):
        if not run or run[-1][2] != x: run.append([i, i, x])
        run[-1][1] = i
    print(f"{t + 1} x 2^24 cycles:", "; ".join(f"{a - 160:+d} to {b - 160:+d}: {x}" for a, b, x in run))
    bad += sum(not 0 <= x <= 100 * (t + 1) for x in e)
print(f"test-long-call: {2 * n} lengths, {bad} counted wrong"); sys.exit(bad != 0)
P
