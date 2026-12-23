#!/bin/sh
# A probe of step 2a (lab/plans/2026-11-28-timers-step2-boards.md, section 3): compile every C adapter of the kind
# for one Cortex-M core with arm-none-eabi-gcc, in the toolchain image, and print which compile. Nothing is linked
# and no board is touched. Usage (in the image, from kinds/timers): sh bench/xprobe.sh CPU   e.g. cortex-m4
set -u
CPU=${1:-cortex-m4}
L=/libs
O=build/xprobe/$CPU
mkdir -p "$O"
case $CPU in
  cortex-m0plus) ARCH="-mcpu=cortex-m0plus -mthumb";;
  cortex-m4) ARCH="-mcpu=cortex-m4 -mthumb -mfloat-abi=soft";;
  cortex-m7) ARCH="-mcpu=cortex-m7 -mthumb -mfloat-abi=soft";;
  cortex-m33) ARCH="-mcpu=cortex-m33 -mthumb -mfloat-abi=soft";;
esac
CC="arm-none-eabi-gcc $ARCH -O2 -g -ffunction-sections -fdata-sections -I."
GCC_INC=$(arm-none-eabi-gcc -print-file-name=include)
try() { name=$1; shift; if $CC "$@" -o "$O/$name.o" 2> "$O/$name.err"; then echo "ok   $name"; else echo "FAIL $name: $(grep -m1 error "$O/$name.err")"; fi; }
try ref -c adapter_ref.c
try ref_primask -DTIMER_PRIMASK=1 -c adapter_ref.c
try multitimer -I$L/multitimer -c adapter_multitimer.c
try app_timer -I$L/app_timer -c adapter_app_timer.c
try app_timer_cc -I$L/app_timer -c adapter_app_timer_cc.c
try app_timer_fr -I$L/app_timer -c adapter_app_timer_fr.c
try app_timer_rw -I$L/app_timer -c adapter_app_timer_rw.c
try equeue -DEQUEUE_PLATFORM_MBED -I$L/equeue -c adapter_equeue.c
try timeout -I$L/timeout -c adapter_timeout.c
try lwip -Ishims/lwip -I$L/lwip/src/include -I$L/lwip/src -c adapter_lwip.c
try lwip_port -Ishims/lwip -I$L/lwip/src/include -c shims/lwip/sys_arch.c
try lwip_memp -w -Ishims/lwip -I$L/lwip/src/include -c $L/lwip/src/core/memp.c
try riot -Ishims/riot -I$L/riot/sys/include -I$L/riot/core/include -I$L/riot/core/lib/include -c adapter_riot_ztimer.c
try riot_core -w -Ishims/riot -I$L/riot/sys/include -I$L/riot/core/include -I$L/riot/core/lib/include -c $L/riot/sys/ztimer/core.c
try nuttx -w -nostdinc -Ishims/nuttx -Ibuild/nuttx_inc -isystem $L/nuttx/include -isystem $GCC_INC -I$L/nuttx/sched -I. -c adapter_nuttx.c
try threadx -w -I$L/threadx -I$L/threadx/common/inc -Iports/host -DTX_TIMER_PROCESS_IN_ISR -DTX_DISABLE_ERROR_CHECKING -c adapter_threadx.c
try contiki -w -Ishims/contiki -I$L/contiki-ng/os -c adapter_contiki.c
try embassy -c adapter_embassy.c
try rtic -c adapter_rtic.c
