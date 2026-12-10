#!/bin/bash
# Build and run the index wrap and configuration check (wrap.cpp) in the
# toolchain container (podman --network none): downloaded code runs only there.
# The library sources are a fetch-libs.sh checkout at the pins of libs.lock
# (BENCHSRC, read only), copied by verify/contract/hostify.py so that the
# Cortex-M interrupt masking becomes host_irq.h's flag, as in the contract check.
# Usage: bash run.sh [NAME-SUBSTRING ...]
# Environment:
#   WRAP_SET (default 1: pxq, RIOT tsrb, Contiki-NG; 2: lwrb, AndersKaloer, ETL,
#   QP LFRB, rigtorp; 3: wizard97, EmbeddedArtistry cbuf, micoring, polycratia;
#   4: rt-spsc, diffstorm cb, DNedic lockfree, Zephyr ring_buf; 5: FreeRTOS stream buffer,
#   Arduino RingBufferN, RT-Thread rt_ringbuffer, Mbed CE CircularBuffer, moodycamel ReaderWriterQueue; 6: the Rust
#   libraries heapless spsc::Queue, bbqueue, embassy-sync Pipe, from verify/wrap/rust, plain runs only: ASan does not
#   instrument Rust code, so the sanitizer run leaves set 6 out),
#   RB_SLOTS (default 128,
#   the benchmark adapters' size), WITH_HELD=1 (the held control), FLAVOUR
#   (plain: -O2, the full run; asan: -O1 with ASan and UBSan, run with
#   WRAP_FAST=1, which stops after 2^16: the sanitizer run, a kind of its own, wrap.cpp's header), BUILD (under ~/vl-scratch), ARCH (x86_64,
#   or i386: -m32, in the image with the 32-bit libraries), WRAP_JOBS, IMG.
# A full run's log becomes its results file with results.py (see there).
set -euo pipefail
cd "$(dirname "$0")"
R=$(git rev-parse --show-toplevel)
BENCHSRC=${BENCHSRC:-$R/firmware/nrf5340-rb-bench}
ARCH=${ARCH:-x86_64}
B=${BUILD:-$HOME/vl-scratch/rb-wrap/build-${FLAVOUR:-plain}-$ARCH}
SL=${RB_SLOTS:-128}
SET=${WRAP_SET:-1}
case $ARCH in
    x86_64) M=; IMG=${IMG:-localhost/verified-libs/toolchain:2026-11-29} ;;
    i386) M=-m32; IMG=${IMG:-localhost/verified-libs/toolchain:2026-12-02} ;;
    *) echo "ARCH: x86_64 or i386" >&2; exit 2 ;;
esac
[ -d "$BENCHSRC/build/libs" ] || { echo "no fetch-libs.sh checkout in $BENCHSRC/build/libs" >&2; exit 2; }
# the checkout must be at the pins of this tree's libs.lock
while read -r n _ c _; do
    case $n in \#*|"") continue ;; esac
    h=$(git -C "$BENCHSRC/build/libs/$n" rev-parse HEAD 2>/dev/null || echo none)
    [ "$h" = "$c" ] || { echo "$n: $h, not the pin $c" >&2; exit 2; }
done < "$R/firmware/nrf5340-rb-bench/libs.lock"
case $B in "$HOME"/vl-scratch/*) rm -rf -- "$B" ;; *) echo "BUILD must be under ~/vl-scratch" >&2; exit 2 ;; esac
mkdir -p "$B"
python3 -I "$R/verify/contract/hostify.py" "$BENCHSRC" "$B/bench" > "$B/hostify.txt"
case ${FLAVOUR:-plain} in
    plain) OPT="-O2" ;;
    asan)  OPT="-O1 -fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer" ;;
    *) echo "FLAVOUR: plain or asan" >&2; exit 2 ;;
esac
HELD=; [ "${WITH_HELD:-0}" = 1 ] && HELD=1
if [ "$SET" = 6 ]; then
    # the Rust set: plain only (the image's rustc is stable, without Rust's sanitizers); the crate beside the checkout
    # copy in the build directory, with firmware/rust-adapters' placeholder crate (its Cargo.toml's paths)
    [ "${FLAVOUR:-plain}" = plain ] || { echo "set 6 (Rust) runs plain only: the sanitizer run leaves it out" >&2; exit 2; }
    cp -r "$R/verify/wrap/rust" "$B/rust"
    mkdir -p "$B/stubs" && cp -r "$R/firmware/rust-adapters/stubs/maitake-sync" "$B/stubs/"
fi
RTGT=; case $ARCH in x86_64) RTGT=x86_64-unknown-linux-gnu ;; i386) RTGT=i686-unknown-linux-gnu ;; esac
# the run's source, for results.py: the commit (+dirty if verify/ differs from it), the image id, the flags
echo "wrap meta: commit=$(git rev-parse --short HEAD)$(git diff --quiet HEAD -- "$R/verify" || echo +dirty)"
echo "wrap meta: image=$IMG ($(podman image inspect --format '{{.Id}}' "$IMG" | cut -c1-12))"
echo "wrap meta: flags=${M:+$M }$OPT"
podman run --rm --network none -e WRAP_FAST -e WRAP_JOBS -e ASAN_OPTIONS=exitcode=86 -e UBSAN_OPTIONS=halt_on_error=1:exitcode=87:print_stacktrace=1 -v "$R/verify:/v:ro,z" -v "$B:/b:Z" -w /b "$IMG" bash -c "
set -e
H=/b/bench; L=\$H/build/libs
F='$M $OPT -g -mno-red-zone -DRB_SLOTS=$SL -DBENCH_NO_ALIGN -DWRAP_SET=$SET ${HELD:+-DWITH_HELD} -I/v/wrap -I/v/contract -I'\$H' -include host_irq.h'
CC=\"gcc \$F -std=gnu11\"; CXX=\"g++ \$F -std=c++20\"
PXQ=\"-I\$L/pxq-ringbuffer-cortex/RingBuffer_PackedState\"
RIOT=\"-I\$H/shims/riot -I\$L/riot/sys/include\"
CK=\"-I\$H/shims/contiki -I\$L/contiki-ng/os\"
mkdir -p o
\$CXX -c /v/wrap/wrap.cpp -o o/wrap.o
\$CXX -c /v/wrap/targets.cpp -o o/targets.o
\$CC -c /v/wrap/mutants.c -o o/mutants.o
\$CC -c /v/wrap/host_stubs.c -o o/host_stubs.o
if [ -n '$HELD' ]; then for h in /v/wrap/held/*.c; do \$CC -c \$h -o o/held_\$(basename \$h .c).o; done; fi
if [ -n '$HELD' ] && [ -f /v/wrap/held/set$SET/build.sh ]; then . /v/wrap/held/set$SET/build.sh; fi
if [ $SET = 1 ]; then
  \$CXX \$PXQ -DRB_ATOMIC_INDEX=1 -DPXQ_SUFFIX=ai1 -c /v/wrap/adapters/pxq_grid.cpp -o o/pxq_grid_ai1.o
  \$CXX \$PXQ -DRB_ATOMIC_INDEX=0 -DPXQ_SUFFIX=ai0 -c /v/wrap/adapters/pxq_grid.cpp -o o/pxq_grid_ai0.o
  \$CXX \$PXQ -c \$H/adapter_pxq.cpp -o o/adapter_pxq.o
  \$CC \$RIOT -c \$H/adapters_wave2/adapter_riot_tsrb.c -o o/adapter_riot.o
  \$CC \$RIOT -c \$L/riot/sys/tsrb/tsrb.c -o o/tsrb.o
  \$CC \$RIOT -c /v/wrap/adapters/riot_grid.c -o o/riot_grid.o
  \$CC \$CK -c \$H/adapters_wave2/adapter_contiki.c -o o/adapter_contiki.o
  \$CC \$CK -c \$L/contiki-ng/os/lib/ringbuf.c -o o/ringbuf.o
  \$CC \$CK -c /v/wrap/adapters/contiki_grid.c -o o/contiki_grid.o
fi
if [ $SET = 2 ]; then
  LW=\"-I\$L/lwrb/lwrb/src/include -I\$L/lwrb/lwrb/src\"
  \$CC \$LW -c \$H/adapter_lwrb.c -o o/adapter_lwrb.o
  \$CC \$LW -c \$L/lwrb/lwrb/src/lwrb/lwrb.c -o o/lwrb.o
  \$CC \$LW -c /v/wrap/adapters/lwrb_grid_at.c -o o/lwrb_grid_at.o
  \$CC \$LW -c /v/wrap/adapters/lwrb_grid_na.c -o o/lwrb_grid_na.o
  AK=\"-I\$L/anders-ringbuffer\"
  \$CC \$AK -c \$H/adapter_anders.c -o o/adapter_anders.o
  \$CC \$AK -c \$L/anders-ringbuffer/ringbuffer.c -o o/anders_ringbuffer.o
  \$CC \$AK -c /v/wrap/adapters/anders_grid.c -o o/anders_grid.o
  ET=\"-I\$L/etl/include\"
  \$CXX \$ET -c \$H/adapter_etl.cpp -o o/adapter_etl.o
  \$CXX \$ET -c \$H/adapters_wave2/adapter_etl_locked.cpp -o o/adapter_etl_locked.o
  \$CXX \$ET -c /v/wrap/adapters/etl_grid.cpp -o o/etl_grid.o
  \$CXX \$ET -c /v/wrap/adapters/etl_bip_grid.cpp -o o/etl_bip_grid.o
  QS=\$L/qp-lfrb/src
  \$CC -I\$QS -c \$H/adapters_wave2/adapter_qp_lfrb.c -o o/adapter_qp_lfrb.o
  \$CC -I\$QS -c \$QS/ring_buf.c -o o/qp_ring_buf.o
  # the variants: the two typedef lines of ring_buf.h edited, as a user does (checked below)
  qpv() {
    d=qpv/\$1; mkdir -p \$d; cp \$QS/ring_buf.c \$d/
    sed -e \"s/^typedef uint16_t RingBufCtr;/typedef \$2 RingBufCtr;/\" -e \"s/^typedef uint8_t RingBufElement;/typedef \$3 RingBufElement;/\" \$QS/ring_buf.h > \$d/ring_buf.h
    grep -q \"^typedef \$2 RingBufCtr;\" \$d/ring_buf.h && grep -q \"^typedef \$3 RingBufElement;\" \$d/ring_buf.h || { echo \"qp variant \$1: typedef edit failed\"; exit 2; }
    \$CC -I\$d -DQP_PFX=\$1_ \"-DQP_NAME=\\\"RingBufCtr \$2, RingBufElement \$3\\\"\" \"-DQP_SIZES=\$4\" -c /v/wrap/adapters/qp_grid.c -o o/qp_\$1.o
  }
  qpv qp8 uint8_t uint8_t 'QP_ROW(1, 2) QP_ROW(2, 128) QP_ROW(3, 255)'
  qpv qp16 uint16_t uint8_t 'QP_ROW(1, 2) QP_ROW(2, 128) QP_ROW(3, 65535)'
  qpv qp32 uint32_t uint8_t 'QP_ROW(1, 2) QP_ROW(2, 128) QP_ROW(3, 100000)'
  qpv qp16e32 uint16_t uint32_t 'QP_ROW(1, 2) QP_ROW(2, 128)'
  RT=\"-I\$L/rigtorp-spscqueue/include\"
  \$CXX \$RT -c \$H/adapters_wave2/adapter_rigtorp.cpp -o o/adapter_rigtorp.o
  \$CXX \$RT -c /v/wrap/adapters/rigtorp_grid.cpp -o o/rigtorp_grid.o
fi
if [ $SET = 4 ]; then
  RT=\"-I\$L/rt-spsc/include\"
  \$CXX \$RT -c \$H/adapters_wave2/adapter_rtspsc.cpp -o o/adapter_rtspsc.o
  \$CXX \$RT -c /v/wrap/adapters/rtspsc_grid.cpp -o o/rtspsc_grid.o
  DS=\"-I\$L/diffstorm-cb/src\"
  \$CC \$DS -c \$H/adapters_wave2/adapter_diffstorm.c -o o/adapter_diffstorm.o
  \$CC \$DS -c \$L/diffstorm-cb/src/cb.c -o o/diffstorm_cb.o
  \$CC \$DS -c /v/wrap/adapters/ds_grid_u8.c -o o/ds_grid_u8.o
  \$CC \$DS -c /v/wrap/adapters/ds_grid_u32.c -o o/ds_grid_u32.o
  \$CC \$DS -std=c99 -D_POSIX_C_SOURCE=200809L -c /v/wrap/adapters/ds_grid_c99.c -o o/ds_grid_c99.o
  LF=\"-I\$L/lockfree-dnedic\"
  \$CXX \$LF -DLOCKFREE_CACHE_COHERENT=false -DLOCKFREE_CACHELINE_LENGTH=64 -c \$H/adapters_wave2/adapter_lockfree.cpp -o o/adapter_lockfree.o
  \$CXX \$LF -DLF_COHERENT=0 -c /v/wrap/adapters/dnedic_grid.cpp -o o/dnedic_nc.o
  \$CXX \$LF -DLF_COHERENT=1 -c /v/wrap/adapters/dnedic_grid.cpp -o o/dnedic_c.o
  \$CXX \$LF -c /v/wrap/adapters/dnedic_bip_grid.cpp -o o/dnedic_bip.o
  ZR=\"-I\$H/shims/zephyr -I\$L/zephyr-ringbuf/include -Wno-deprecated-declarations\"
  \$CC \$ZR -c \$H/adapters_wave2/adapter_zephyr.c -o o/adapter_zephyr.o
  \$CC \$ZR -DZEPHYR_RB_SMP=1 -c \$H/adapters_wave2/adapter_zephyr.c -o o/adapter_zephyr_smp.o
  \$CC \$ZR -DZG_PFX=zg_ -DZG_SMP=0 -DZG_LARGE=0 -c /v/wrap/adapters/zephyr_grid.c -o o/zg.o
  \$CC \$ZR -DZG_PFX=zgs_ -DZG_SMP=1 -DZG_LARGE=0 -c /v/wrap/adapters/zephyr_grid.c -o o/zgs.o
  \$CC \$ZR -DZG_PFX=zgl_ -DZG_SMP=0 -DZG_LARGE=1 -c /v/wrap/adapters/zephyr_grid.c -o o/zgl.o
  \$CC \$ZR -DZG_PFX=zgsl_ -DZG_SMP=1 -DZG_LARGE=1 -c /v/wrap/adapters/zephyr_grid.c -o o/zgsl.o
  \$CC \$ZR -DZG_PFX=zgi_ -DZG_SMP=0 -DZG_LARGE=0 -DZG_ITEM=1 -c /v/wrap/adapters/zephyr_grid.c -o o/zgi.o
fi
if [ $SET = 5 ]; then
  # FreeRTOS stream buffer: the benchmark's shim, and for the library and the grid its config with dynamic
  # allocation on as well (adapters/freertos_cfg, first on the include path)
  FRS=\"-I\$H/shims/freertos -I\$L/freertos-kernel/include\"
  FRD=\"-I/v/wrap/adapters/freertos_cfg \$FRS\"
  \$CC \$FRS -c \$H/adapters_wave2/adapter_freertos_sb.c -o o/adapter_freertos_sb.o
  \$CC \$FRD -c \$L/freertos-kernel/stream_buffer.c -o o/freertos_stream_buffer.o
  \$CC \$FRS -c \$H/shims/freertos/freertos_shim.c -o o/freertos_shim.o
  \$CC \$FRD -c /v/wrap/adapters/freertos_grid.c -o o/freertos_grid.o
  ARD=\"-I\$H/shims/arduino -I\$L/arduino-api -I\$L/arduino-renesas/cores/arduino\"
  \$CXX \$ARD -c \$H/adapters_wave2/adapter_arduino_rb.cpp -o o/adapter_arduino_plain.o
  \$CXX \$ARD -DARDUINO_SAFE=1 -c \$H/adapters_wave2/adapter_arduino_rb.cpp -o o/adapter_arduino_safe.o
  \$CXX \$ARD -c /v/wrap/adapters/arduino_grid.cpp -o o/arduino_grid.o
  RTT=\"-I\$H/shims/rtthread -I\$L/rt-thread/components/drivers/include\"
  \$CC \$RTT -c \$H/adapters_wave2/adapter_rtthread_rb.c -o o/adapter_rtthread_plain.o
  \$CC \$RTT -DRTT_LOCKED=1 -c \$H/adapters_wave2/adapter_rtthread_rb.c -o o/adapter_rtthread_locked.o
  \$CC \$RTT -c \$L/rt-thread/components/drivers/ipc/ringbuffer.c -o o/rtthread_ringbuffer.o
  \$CC \$RTT -c /v/wrap/adapters/rtthread_grid.c -o o/rtthread_grid.o
  MB=\"-I\$H/shims/mbed -I\$L/mbed-ce/platform/include\"
  \$CXX \$MB -c \$H/adapters_wave2/adapter_mbed_cb.cpp -o o/adapter_mbed_cb.o
  \$CXX \$MB -c /v/wrap/adapters/mbed_grid.cpp -o o/mbed_grid.o
  # moodycamel: as the benchmark builds it (atomicops.h through its FreeRTOS branch, declaration-only stubs;
  # exceptions off)
  MC=\"-DFREERTOS -I\$H/shims/moodycamel -I\$L/moodycamel-rwq -fno-exceptions\"
  \$CXX \$MC -c \$H/adapters_wave2/adapter_moodycamel.cpp -o o/adapter_moodycamel.o
  \$CXX \$MC -c /v/wrap/adapters/moodycamel_grid.cpp -o o/moodycamel_grid.o
fi
if [ $SET = 3 ]; then
  W97=\"-I\$L/wizard97-ringbuf\"
  \$CXX \$W97 -c \$H/adapters_wave2/adapter_wizard97_plain.cpp -o o/adapter_w97p.o
  \$CXX \$W97 -c \$H/adapters_wave2/adapter_wizard97_primask.cpp -o o/adapter_w97m.o
  \$CXX \$W97 -DW97_LOCKED=0 -c /v/wrap/adapters/wizard97_grid.cpp -o o/w97_plain.o
  \$CXX \$W97 -DW97_LOCKED=1 -c /v/wrap/adapters/wizard97_grid.cpp -o o/w97_locked.o
  EA=\"-I\$L/embeddedartistry/examples/c/circular_buffer\"
  \$CC \$EA -c \$H/adapters_wave2/adapter_ea_cbuf.c -o o/adapter_ea.o
  \$CC \$EA -c \$L/embeddedartistry/examples/c/circular_buffer/circular_buffer_no_modulo_threadsafe.c -o o/ea_ts.o
  for v in mod nomod ts; do \$CC \$EA -c /v/wrap/adapters/ea_grid_\$v.c -o o/ea_grid_\$v.o; done
  # micoring: the SPSC_ATOMIC mode from the generated config first on the include path, the single-context
  # mode from the library's own (each grid file checks the mode it got)
  MA=\"-I\$H/build/gen/micoring -I\$L/micoring/include -I\$L/micoring/src\"
  MS=\"-I\$L/micoring/include -I\$L/micoring/src\"
  \$CC \$MA -c \$H/adapters_wave2/adapter_micoring.c -o o/adapter_micoring.o
  \$CC \$MA -c \$L/micoring/src/mring.c -o o/micoring_mring.o
  \$CC \$MA -c /v/wrap/adapters/mico_grid_atomic.c -o o/mico_atomic.o
  \$CC \$MS -c /v/wrap/adapters/mico_grid_single.c -o o/mico_single.o
  # polycratia uses try/catch: exceptions on (as in the benchmark's libs.mk)
  PC=\"-I\$L/polycratia-spscring/include -fexceptions\"
  \$CXX \$PC -c \$H/adapters_wave2/adapter_polycratia.cpp -o o/adapter_polycratia.o
  \$CXX \$PC -c /v/wrap/adapters/polycratia_grid.cpp -o o/polycratia_grid.o
fi
RUSTLIB=
if [ $SET = 6 ]; then
  \$CC -c /v/wrap/rust/rust_grid.c -o o/rust_grid.o
  (cd /b/rust && cargo build -q --offline --locked --release --target $RTGT --target-dir /b/rust-target)
  RUSTLIB=/b/rust-target/$RTGT/release/libvl_wrap_rust.a
fi
g++ $M $OPT -o wrap o/*.o \$RUSTLIB
echo \"wrap check: set $SET, RB_SLOTS=$SL, $ARCH, ${FLAVOUR:-plain}\${WRAP_FAST:+, fast}\"
./wrap \"\$@\"
" _ "$@"
