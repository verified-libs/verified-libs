#!/bin/bash
# Run the GenMC model checks in the pinned toolchain image.
# Uses the library sources fetched by ../../firmware/nrf5340-rb-bench/fetch-libs.sh.
# Each check states its expected outcome. Passing libraries come with
# negative controls (deliberately broken variants that MUST fail); findings
# come with the smallest change that makes them pass, which locates them.
# If any outcome differs from the expectation, the run fails.
# Usage (on lib-lab1): bash run.sh
set -euo pipefail
cd "$(dirname "$0")"
IMG=verified-libs/toolchain:2026-11-05
bash ../../firmware/nrf5340-rb-bench/fetch-libs.sh >/dev/null
LIBS=firmware/nrf5340-rb-bench/build/libs
LWRB=$LIBS/lwrb/lwrb/src
DS=$LIBS/diffstorm-cb-547d0812/src
DSNEW=$LIBS/diffstorm-cb/src

# lwrb mutant: every release store becomes relaxed (copy; original untouched)
mkdir -p build/mutant/lwrb
sed 's/memory_order_release/memory_order_relaxed/g' "../../$LWRB/lwrb/lwrb.c" > build/mutant/lwrb/lwrb.c

# diffstorm variants (copies; original untouched):
#  ds_ow:     the overwrite-flag load at cb.c:373 uses the library's own
#             CB_ATOMIC_LOAD_OW (1-byte) instead of a 32-bit load
#  ds_ow_acq: ds_ow + one barrier after the consumer's index loads
mkdir -p build/ds_ow build/ds_ow_acq
sed '373s/CB_ATOMIC_LOAD(&cb_ptr->overwrite)/CB_ATOMIC_LOAD_OW(cb_ptr)/' "../../$DS/cb.c" > build/ds_ow/cb.c
grep -q 'CB_ATOMIC_LOAD_OW(cb_ptr)) {' build/ds_ow/cb.c || { echo "ds_ow: patch did not apply" >&2; exit 1; }
awk '/^cb_result_t cb_remove_ex\(/{inr=1}
     inr && /CbIndex current_in = CB_ATOMIC_LOAD\(&cb_ptr->in\);/{print; print "    CB_MEMORY_BARRIER(); /* added: acquire ordering */"; inr=0; next}
     {print}' build/ds_ow/cb.c > build/ds_ow_acq/cb.c
grep -q 'added: acquire ordering' build/ds_ow_acq/cb.c || { echo "ds_ow_acq: patch did not apply" >&2; exit 1; }
for d in ds_ow ds_ow_acq; do cp ../../$DS/*.h build/$d/; done

# Atomics-based SPSC libraries (spsc_c.c / spsc_cxx.cpp), each with two
# mutants (copies; originals untouched): every release store becomes relaxed
# ("rel"), or every acquire load becomes relaxed ("acq"), in C11/C++11 and
# GCC __atomic spelling. Both must fail.
M=build/mut
rm -rf $M
mut() {  # lib, kind (rel|acq), source file, path inside the include dir
    local d=$M/$1-$2/$(dirname "$4") s
    mkdir -p "$d"
    if [ "$2" = rel ]; then s='s/memory_order_release/memory_order_relaxed/g; s/__ATOMIC_RELEASE/__ATOMIC_RELAXED/g'
    else s='s/memory_order_acquire/memory_order_relaxed/g; s/__ATOMIC_ACQUIRE/__ATOMIC_RELAXED/g'; fi
    sed "$s" "../../$3" > "$d/$(basename "$4")"
    ! cmp -s "../../$3" "$d/$(basename "$4")" || { echo "mutant $1-$2: no change" >&2; exit 1; }
}
for k in rel acq; do
    true   # each library's mutants are its own lines (tools-v1.20.0); the loop is never empty
    mut rigtorp $k $LIBS/rigtorp-spscqueue/include/rigtorp/SPSCQueue.h rigtorp/SPSCQueue.h
    # ETL headers include each other by relative path: copy the whole tree.
    mkdir -p $M/etl-$k && cp -r ../../$LIBS/etl/include/etl $M/etl-$k/
    mut etl $k $LIBS/etl/include/etl/queue_spsc_atomic.h etl/queue_spsc_atomic.h
    mut polycratia $k $LIBS/polycratia-spscring/include/spscring/spscring.hpp spscring/spscring.hpp
    mut rtspsc $k $LIBS/rt-spsc/include/rtq/spsc_queue.hpp rtq/spsc_queue.hpp
    mut kostyk $k $LIBS/kostyk-lockfree/include/lockfree.h lockfree.h
    mut qp $k $LIBS/qp-lfrb/src/ring_buf.c ring_buf.c
    cp ../../$LIBS/qp-lfrb/src/ring_buf.h $M/qp-$k/
    mut qp_block $k $LIBS/qp-lfrb/src/ring_buf_block.c ring_buf_block.c
    cp $M/qp-$k/ring_buf.c $M/qp-$k/ring_buf.h $M/qp_block-$k/
    mut micoring $k $LIBS/micoring/src/mring.c mring.c
    mut micoring_zc $k $LIBS/micoring/src/mring_zc.c mring_zc.c
    mut lwrb $k $LWRB/lwrb/lwrb.c lwrb/lwrb.c
    mut zephyr $k $LIBS/zephyr-ringbuf/include/zephyr/sys/ring_buffer.h zephyr/sys/ring_buffer.h
    # lockfree's headers include each other by relative path: copy the tree.
    mkdir -p $M/lockfree-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lockfree-$k/
    mut lockfree $k $LIBS/lockfree-dnedic/lockfree/spsc/ring_buf_impl.hpp lockfree/spsc/ring_buf_impl.hpp
    mkdir -p $M/lfmpmc-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lfmpmc-$k/
    mut lfmpmc $k $LIBS/lockfree-dnedic/lockfree/mpmc/queue_impl.hpp lockfree/mpmc/queue_impl.hpp
    mut pxq $k $LIBS/pxq-ringbuffer-cortex/RingBuffer_PackedState/RingBuffer_PackedState.h RingBuffer_PackedState.h
    # tools-v1.10: the bipartite buffers' own files (their trees copied, as above)
    mkdir -p $M/lockfree_bip-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lockfree_bip-$k/
    mut lockfree_bip $k $LIBS/lockfree-dnedic/lockfree/spsc/bipartite_buf_impl.hpp lockfree/spsc/bipartite_buf_impl.hpp
    mkdir -p $M/etl_bip-$k && cp -r ../../$LIBS/etl/include/etl $M/etl_bip-$k/
    mut etl_bip $k $LIBS/etl/include/etl/bip_buffer_spsc_atomic.h etl/bip_buffer_spsc_atomic.h
done

# pxq with its two signal fences removed: what they mean between two threads in
# C/C++ (nothing). GenMC takes a signal fence as a thread fence (signal_fence.c),
# so this copy is the model by the standard (README, pxq).
mkdir -p $M/pxq-nosf
sed 's/__atomic_signal_fence([^)]*)/((void)0)/g' "../../$LIBS/pxq-ringbuffer-cortex/RingBuffer_PackedState/RingBuffer_PackedState.h" > $M/pxq-nosf/RingBuffer_PackedState.h
[ "$(grep -c '((void)0)' $M/pxq-nosf/RingBuffer_PackedState.h)" = 2 ] || { echo "pxq-nosf: expected 2 signal fences" >&2; exit 1; }

# ETL queue_mpmc_mutex control: a copy of ETL whose etl::mutex does not lock.
rm -rf build/mpmc-nolock && mkdir -p build/mpmc-nolock && cp -r ../../$LIBS/etl/include/etl build/mpmc-nolock/
python3 -I - build/mpmc-nolock/etl/mutex/mutex_gcc_sync.h <<'PY'
import sys
p = sys.argv[1]; s = open(p).read()
old = "      while (__sync_lock_test_and_set(&flag, 1U))\n      {\n      }"
assert old in s, "mutex patch did not apply"
open(p, "w").write(s.replace(old, "      /* mutant: does not lock */"))
PY

# each label names the commit libs.lock pins (the reviewer, 2026-12-13: a result made at a new pin must not carry an old one)
pin() { awk -v n="$1" '$1 == n {print substr($3, 1, 8)}' ../../firmware/nrf5340-rb-bench/libs.lock; }
podman run --rm -v "$PWD/../..":/work:Z -w /work "$IMG" bash -c "
  check() {  # name, expect (pass|fail), test file, extra args...
    name=\$1; expect=\$2; file=\$3; shift 3
    rc=0; out=\$(genmc --rc11 \${GOPTS:-} -- \"\$@\" verify/genmc/\$file 2>&1) || rc=\$?
    err=\$(echo \"\$out\" | grep -m1 -E '^Error|violation|race|Mixed-size|^Warning: Unordered writes' || true)
    # pass: GenMC says so. fail: GenMC itself found an error: its exit code 42, and the text of it. Anything else (its own
    # crash 134, a harness that does not compile 5, a missing file 17, a time limit) checked nothing: neither a pass nor
    # a control that was caught (the reviewer, 2026-12-22)
    if [ \$rc = 0 ] && echo \"\$out\" | grep -q 'No errors were detected'; then got=pass
    elif [ \$rc = 42 ] && [ -n \"\$err\" ]; then got=fail; else got=crash; fi
    execs=\$(echo \"\$out\" | sed -n 's/Number of complete executions explored: //p')
    # A pass with 0 complete executions checked nothing (bounds too tight).
    [ \$got = pass ] && [ \"\${execs:-0}\" = 0 ] && got=vacuous
    printf '%-52s expect %-4s got %-4s executions %-6s %s\n' \"\$name\" \$expect \$got \"\${execs:--}\" \"\$err\"
    [ \$got = \$expect ] || { echo \"\$out\" | tail -n 8 | sed 's/^/    | /'; return 1; }
  }
  ok=0
  echo '== lwrb'
  check 'lwrb v3.4.0 (C11 atomics)'                    pass lwrb_spsc.c -I$LWRB/include -I$LWRB || ok=1
  check 'control: LWRB_DISABLE_ATOMIC'                 fail lwrb_spsc.c -DLWRB_DISABLE_ATOMIC -I$LWRB/include -I$LWRB || ok=1
  check 'control: release -> relaxed mutant'           fail lwrb_spsc.c -I$LWRB/include -Iverify/genmc/build/mutant || ok=1
  check 'lwrb v3.4.0 lwrb_write_byte/lwrb_read_byte'   pass lwrb_spsc.c -DBYTE_API -I$LWRB/include -I$LWRB || ok=1
  check 'control: byte API, LWRB_DISABLE_ATOMIC'       fail lwrb_spsc.c -DBYTE_API -DLWRB_DISABLE_ATOMIC -I$LWRB/include -I$LWRB || ok=1
  check 'control: byte API, release -> relaxed mutant' fail lwrb_spsc.c -DBYTE_API -I$LWRB/include -Iverify/genmc/build/mutant || ok=1
  check 'control: byte API, acquire -> relaxed mutant' fail lwrb_spsc.c -DBYTE_API -I$LWRB/include -Iverify/genmc/build/mut/lwrb-acq || ok=1
  check 'probe FULL reachable: byte API'               fail lwrb_spsc.c -DBYTE_API -DPROBE_FULL -I$LWRB/include -I$LWRB || ok=1
  check 'probe EMPTY reachable: byte API'              fail lwrb_spsc.c -DBYTE_API -DPROBE_EMPTY -I$LWRB/include -I$LWRB || ok=1
  echo '== diffstorm cb (findings, see ../findings/)'
  check 'diffstorm 547d0812 as is'                     fail diffstorm_spsc.c -I$DS || ok=1
  check 'diffstorm 3a3df1c (fixed upstream) as is' pass diffstorm_spsc.c -DCB_ATOMIC_INDEX_TYPE=uint32_t -I$DSNEW || ok=1
  check 'diffstorm, 1-byte overwrite load only'        fail diffstorm_spsc.c -Iverify/genmc/build/ds_ow || ok=1
  check 'diffstorm, 1-byte overwrite load + acquire'   pass diffstorm_spsc.c -Iverify/genmc/build/ds_ow_acq || ok=1
  check 'diffstorm 3a3df1c block calls, threshold 1' pass cb_block.c -DCB_ATOMIC_INDEX_TYPE=uint32_t -DCB_MEMCPY_THRESHOLD=1 -DBLK=2 -DBUF=4 -I$DSNEW || ok=1
  check 'diffstorm 3a3df1c block calls, threshold 8' pass cb_block.c -DCB_ATOMIC_INDEX_TYPE=uint32_t -DBLK=8 -DBUF=16 -I$DSNEW || ok=1
  # C++: verify/genmc/shims first (libstdc++ vs. GenMC's own libc headers).
  CXX='-std=c++17 -fno-exceptions -Iverify/genmc/shims'
  M=verify/genmc/build/mut
  lib() {  # label, -D name, test file, include args (the mutant dir goes first)
    label=\$1; def=\$2; file=\$3; shift 3
    flags=\"\"; case \$file in *.cpp) flags=\$CXX;; esac
    [ \$def = POLYCRATIA ] && flags=\"-std=c++17 -Iverify/genmc/shims\"   # needs exceptions
    # rigtorp from cd49c7c uses C++20 (requires-clauses); its earlier pin builds the same as C++20
    [ \$def = RIGTORP ] && flags=\"-std=c++20 -fno-exceptions -Iverify/genmc/shims\"
    low=\$(echo \$def | tr A-Z a-z)
    check \"\$label\"                        pass \$file \$flags -DLIB_\$def \"\$@\" || ok=1
    check \"control: \$low release -> relaxed\" fail \$file \$flags -DLIB_\$def -I\$M/\$low-rel \"\$@\" || ok=1
    check \"control: \$low acquire -> relaxed\" fail \$file \$flags -DLIB_\$def -I\$M/\$low-acq \"\$@\" || ok=1
  }
  echo '== atomics-based SPSC libraries'
  lib 'rigtorp SPSCQueue $(pin rigtorp-spscqueue)'        RIGTORP    spsc_cxx.cpp -I$LIBS/rigtorp-spscqueue/include
  lib 'ETL queue_spsc_atomic 20.49.0'    ETL        spsc_cxx.cpp -I$LIBS/etl/include
  lib 'polycratia spscring $(pin polycratia-spscring)'     POLYCRATIA spsc_cxx.cpp -I$LIBS/polycratia-spscring/include
  lib 'rt-spsc $(pin rt-spsc)'                 RTSPSC     spsc_cxx.cpp -I$LIBS/rt-spsc/include
  lib 'kostyk348 lf_spsc $(pin kostyk-lockfree)'       KOSTYK     spsc_c.c     -I$LIBS/kostyk-lockfree/include
  lib 'QuantumLeaps LFRB $(pin qp-lfrb)'       QP         spsc_c.c     -I$LIBS/qp-lfrb/src
  # micoring: generated SPSC-mode config (fetch-libs.sh) next to mring.h.
  lib 'micoring $(pin micoring) (SPSC mode)'    MICORING   spsc_c.c     -Ifirmware/nrf5340-rb-bench/build/gen/micoring -I$LIBS/micoring/src
  lib 'micoring $(pin micoring) (SPSC padded mode)' MICORING spsc_c.c -Ifirmware/nrf5340-rb-bench/build/gen/micoring/padded -I$LIBS/micoring/src
  lib 'micoring $(pin micoring) (SPSC shadow mode)' MICORING spsc_c.c -Ifirmware/nrf5340-rb-bench/build/gen/micoring/shadow -I$LIBS/micoring/src
  lib 'micoring $(pin micoring) (SPSC padded + shadow mode)' MICORING spsc_c.c -Ifirmware/nrf5340-rb-bench/build/gen/micoring/both -I$LIBS/micoring/src
  lib 'Zephyr ring_buf v4.5.0 (CONFIG_SMP)' ZEPHYR   spsc_c.c     -Ifirmware/nrf5340-rb-bench/shims/zephyr -I$LIBS/zephyr-ringbuf/include
  lib 'DNedic lockfree 3.0.1 spsc::RingBuf' LOCKFREE  spsc_cxx.cpp -I$LIBS/lockfree-dnedic
  lib 'DNedic lockfree 3.0.1 spsc::BipartiteBuf' LOCKFREE_BIP spsc_cxx.cpp -I$LIBS/lockfree-dnedic
  lib 'ETL bip_buffer_spsc_atomic 20.49.0' ETL_BIP spsc_cxx.cpp -I$LIBS/etl/include
  # Optional further checks: every verify/genmc/extra/*.sh, sourced here
  # (same check function, LIBS and ok).
  for x in verify/genmc/extra/*.sh; do [ -f \"\$x\" ] && . \"\$x\"; done
  echo '== block and zero-copy APIs (block_c.c / block_cxx.cpp)'
  # Positive check, both mutants (release -> relaxed, acquire -> relaxed;
  # must fail), and for multi-byte APIs four reachability probes that must
  # fail (full, partial write, empty, partial read: see block_probe.h).
  # Bounds: N=7 bytes, 6 calls per thread where the state space allows it,
  # else the defaults in the test files (N=5).
  BIG='-DN=7 -DMAXCALLS=6'
  blk() {  # label, -D name, test file, mutant dir name, probes (yes|no), bounds, include args
    label=\$1; def=\$2; file=\$3; mdir=\$4; probes=\$5; bounds=\$6; shift 6
    flags=\"\"; case \$file in *.cpp) flags=\$CXX;; esac
    [ \$def = POLYCRATIA_N ] && flags=\"-std=c++17 -Iverify/genmc/shims\"   # needs exceptions
    check \"\$label\"                          pass \$file \$flags \$bounds -DLIB_\$def \"\$@\" || ok=1
    check \"control: \$label, release -> relaxed\" fail \$file \$flags \$bounds -DLIB_\$def -I\$M/\$mdir-rel \"\$@\" || ok=1
    check \"control: \$label, acquire -> relaxed\" fail \$file \$flags \$bounds -DLIB_\$def -I\$M/\$mdir-acq \"\$@\" || ok=1
    if [ \$probes = yes ]; then
      for pr in FULL PARTIAL_W EMPTY PARTIAL_R; do
        check \"probe \$pr reachable: \$label\" fail \$file \$flags \$bounds -DLIB_\$def -DPROBE_\$pr \"\$@\" || ok=1
      done
    fi
  }
  LW=\"-I$LWRB/include -I$LWRB\"
  MR=\"-Ifirmware/nrf5340-rb-bench/build/gen/micoring -I$LIBS/micoring/src\"
  MZI=-I$LIBS/micoring/include   # mring_zc.h
  blk 'lwrb write/read, multi-byte'        LWRB_BLOCK     block_c.c   lwrb       yes \"\$BIG\" \$LW
  check 'probe WRAP reachable: lwrb write/read'   fail block_c.c \$BIG -DLIB_LWRB_BLOCK -DPROBE_WRAP \$LW || ok=1
  blk 'lwrb zero-copy (linear block)'      LWRB_ZC        block_c.c   lwrb       yes \"\$BIG\" \$LW
  check 'probe WRAP reachable: lwrb zero-copy'    fail block_c.c \$BIG -DLIB_LWRB_ZC -DPROBE_WRAP \$LW || ok=1
  blk 'polycratia try_push_n/try_pop_n'    POLYCRATIA_N   block_cxx.cpp polycratia yes \"\$BIG\" -I$LIBS/polycratia-spscring/include
  blk 'micoring push_many/pop_many'        MICORING_MANY  block_c.c   micoring   yes '' \$MR
  blk 'micoring peek + pop(NULL)'          MICORING_PEEK  block_c.c   micoring   no  '' \$MR
  blk 'micoring push_many/pop_many, padded mode' MICORING_MANY block_c.c micoring yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/padded -I$LIBS/micoring/src
  blk 'micoring peek + pop(NULL), padded mode' MICORING_PEEK block_c.c micoring no '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/padded -I$LIBS/micoring/src
  blk 'micoring push_many/pop_many, shadow mode' MICORING_MANY block_c.c micoring yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/shadow -I$LIBS/micoring/src
  blk 'micoring peek + pop(NULL), shadow mode' MICORING_PEEK block_c.c micoring no '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/shadow -I$LIBS/micoring/src
  blk 'micoring push_many/pop_many, padded + shadow mode' MICORING_MANY block_c.c micoring yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/both -I$LIBS/micoring/src
  blk 'micoring peek + pop(NULL), padded + shadow mode' MICORING_PEEK block_c.c micoring no '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/both -I$LIBS/micoring/src
  blk 'micoring zero-copy, SPSC mode' MICORING_ZC block_c.c micoring_zc yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring \$MZI -I$LIBS/micoring/src
  blk 'micoring zero-copy, padded mode' MICORING_ZC block_c.c micoring_zc yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/padded \$MZI -I$LIBS/micoring/src
  blk 'micoring zero-copy, shadow mode' MICORING_ZC block_c.c micoring_zc yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/shadow \$MZI -I$LIBS/micoring/src
  blk 'micoring zero-copy, padded + shadow mode' MICORING_ZC block_c.c micoring_zc yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/both \$MZI -I$LIBS/micoring/src
  blk 'ETL front(value) + pop()'           ETL_FRONT      block_cxx.cpp etl      no  '' -I$LIBS/etl/include
  blk 'ETL empty() + front() ref + pop()'  ETL_FRONT_REF  block_cxx.cpp etl      no  '' -I$LIBS/etl/include
  ZR=\"-Ifirmware/nrf5340-rb-bench/shims/zephyr -I$LIBS/zephyr-ringbuf/include\"
  blk 'Zephyr put/get, multi-byte (SMP)'    ZEPHYR_BLOCK   block_c.c   zephyr     yes \"\$BIG\" \$ZR
  blk 'Zephyr zero-copy put_ptr/get_ptr (SMP)' ZEPHYR_ZC   block_c.c   zephyr     yes \"\$BIG\" \$ZR
  QPI=-I$LIBS/qp-lfrb/src   # with single calls on one side a thread makes one call per byte: N=5, 6 calls
  blk 'QuantumLeaps LFRB put_block/get_block' QP_BLOCK  block_c.c   qp_block   yes \"\$BIG\" \$QPI
  check 'probe WRAP reachable: QuantumLeaps LFRB put_block' fail block_c.c \$BIG -DLIB_QP_BLOCK -DPROBE_WRAP \$QPI || ok=1
  blk 'QuantumLeaps LFRB put_block, single get' QP_PUT_BLOCK block_c.c qp_block no '-DMAXCALLS=6' \$QPI
  blk 'QuantumLeaps LFRB single put, get_block' QP_GET_BLOCK block_c.c qp_block no '-DMAXCALLS=6' \$QPI
  blk 'lockfree RingBuf bulk Write/Read'    LOCKFREE_BULK  block_cxx.cpp lockfree yes \"\$BIG\" -I$LIBS/lockfree-dnedic
  echo '== MPMC: ETL queue_mpmc_mutex, threads (mpmc_cxx.cpp)'
  # Its documented mode: threads, the queue's own mutex (a spin lock on the
  # __sync builtins; -DETL_NO_STD_MUTEX selects it, as on bare metal). 2+2
  # threads do not finish in 20 min, so 2 producers + 1 consumer and
  # 1 producer + 2 consumers, each with the no-lock control and probes.
  EM=\"\$CXX -DETL_NO_STD_MUTEX -DLIB_ETL_MPMC\"
  for cfg in '-DNP=2 -DNC=1 -DK=2' '-DNP=1 -DNC=2 -DK=4'; do
    check \"ETL queue_mpmc_mutex 20.49.0, \$cfg\"         pass mpmc_cxx.cpp \$EM \$cfg -I$LIBS/etl/include || ok=1
    check \"control: mutex that does not lock, \$cfg\"      fail mpmc_cxx.cpp \$EM \$cfg -Iverify/genmc/build/mpmc-nolock || ok=1
    check \"probe FULL reachable, \$cfg\"                   fail mpmc_cxx.cpp \$EM \$cfg -DPROBE_FULL -I$LIBS/etl/include || ok=1
    check \"probe EMPTY reachable, \$cfg\"                  fail mpmc_cxx.cpp \$EM \$cfg -DPROBE_EMPTY -I$LIBS/etl/include || ok=1
  done
  echo '== MPMC: DNedic lockfree 3.0.1 mpmc::Queue, threads (mpmc_cxx.cpp)'
  # Lock-free (CAS on the read/write counters, a per-slot sequence count).
  # Its capacity must be a power of 2 above 2, so CAP=4; K is chosen so the
  # queue still runs full (6 values). RETRY=2: with 3 the 2+1 and 1+2 runs
  # did not finish in 40 min. Push also returns false while another producer
  # is writing the slot (not only when full); the retries cover that.
  LM=\"\$CXX -DLIB_LOCKFREE_MPMC -DCAP=4 -DRETRY=2\"
  for cfg in '-DNP=2 -DNC=1 -DK=3' '-DNP=1 -DNC=2 -DK=6'; do
    check \"lockfree mpmc::Queue 3.0.1, \$cfg\"            pass mpmc_cxx.cpp \$LM \$cfg -I$LIBS/lockfree-dnedic || ok=1
    check \"control: lockfree mpmc release -> relaxed, \$cfg\" fail mpmc_cxx.cpp \$LM \$cfg -I\$M/lfmpmc-rel || ok=1
    check \"control: lockfree mpmc acquire -> relaxed, \$cfg\" fail mpmc_cxx.cpp \$LM \$cfg -I\$M/lfmpmc-acq || ok=1
    check \"probe FULL reachable, lockfree, \$cfg\"         fail mpmc_cxx.cpp \$LM \$cfg -DPROBE_FULL -I$LIBS/lockfree-dnedic || ok=1
    check \"probe EMPTY reachable, lockfree, \$cfg\"        fail mpmc_cxx.cpp \$LM \$cfg -DPROBE_EMPTY -I$LIBS/lockfree-dnedic || ok=1
  done
  echo '== pxq RingBuffer_PackedState 1.7.0 6cd6a76, two cores (CrossCore), host build: relaxed atomics + acquire/release'
  # Host threads are two cores in pxq's README: Topology::CrossCore<...>, with
  # a lock that excludes the other thread where a side is guarded
  # (pxq_genmc.h). The atomics build (RB_ATOMIC_INDEX 1: hosts and Thumb-2
  # cores); the volatile build of Cortex-M0/M0+/M23 is not checked here.
  # RB_THREAD_SANITIZER=1: the library's mode for analysis tools (two 16-bit
  # loads instead of one 32-bit load over both fields).
  PX=\"-std=c++20 -fno-exceptions -Wno-unknown-attributes -Iverify/genmc/shims -DRB_THREAD_SANITIZER=1 -DRB_COPY_LOOP_MAX=255\"
  PXI=-I$LIBS/pxq-ringbuffer-cortex/RingBuffer_PackedState
  check 'pxq CrossCore<SPSC> push/pop'                       pass spsc_cxx.cpp \$PX -DLIB_PXQ \$PXI || ok=1
  check 'control: pxq release -> relaxed'                    fail spsc_cxx.cpp \$PX -DLIB_PXQ -I\$M/pxq-rel \$PXI || ok=1
  check 'control: pxq acquire -> relaxed'                    fail spsc_cxx.cpp \$PX -DLIB_PXQ -I\$M/pxq-acq \$PXI || ok=1
  # GenMC takes a signal fence as a thread fence: signal_fence.c passes with
  # them, fails without. So every passing pxq check runs once more on the copy
  # without them (NOSF, the standard's meaning), and the two one-core controls
  # run only on that copy: as is, their signal fences would make them pass.
  NOSF=-I\$M/pxq-nosf
  check 'GenMC: signal fence taken as a thread fence'        pass signal_fence.c || ok=1
  check 'GenMC: the same without the fences'                 fail signal_fence.c -DNO_FENCE || ok=1
  check 'pxq CrossCore<SPSC>, NOSF'                          pass spsc_cxx.cpp \$PX -DLIB_PXQ \$NOSF \$PXI || ok=1
  check 'control: pxq SPSC<> (one core), two threads, NOSF'  fail spsc_cxx.cpp \$PX -DLIB_PXQ -DPXQ_PLAIN_SPSC \$NOSF \$PXI || ok=1
  check 'control: pxq CrossCore<SPSC, Dmb::Off>, NOSF'       fail spsc_cxx.cpp \$PX -DLIB_PXQ -DPXQ_DMB_OFF \$NOSF \$PXI || ok=1
  for v in PXQ_N PXQ_ZC PXQ_PEEK; do
    probes=yes; bounds=\"\$BIG\"; [ \$v = PXQ_PEEK ] && { probes=no; bounds=''; }
    check \"pxq \$v\"                               pass block_cxx.cpp \$PX \$bounds -DLIB_\$v \$PXI || ok=1
    check \"pxq \$v, NOSF\"                         pass block_cxx.cpp \$PX \$bounds -DLIB_\$v \$NOSF \$PXI || ok=1
    check \"control: pxq \$v, release -> relaxed\"  fail block_cxx.cpp \$PX \$bounds -DLIB_\$v -I\$M/pxq-rel \$PXI || ok=1
    check \"control: pxq \$v, acquire -> relaxed\"  fail block_cxx.cpp \$PX \$bounds -DLIB_\$v -I\$M/pxq-acq \$PXI || ok=1
    if [ \$probes = yes ]; then
      for pr in FULL PARTIAL_W EMPTY PARTIAL_R; do
        check \"probe \$pr reachable: pxq \$v\"       fail block_cxx.cpp \$PX \$bounds -DLIB_\$v -DPROBE_\$pr \$PXI || ok=1
      done
    fi
  done
  for cfg in '-DPXQ_MPSC -DNP=2 -DNC=1 -DK=2' '-DPXQ_SPMC -DNP=1 -DNC=2 -DK=4' '-DPXQ_MPMC -DNP=2 -DNC=1 -DK=2' '-DPXQ_MPMC -DNP=1 -DNC=2 -DK=4' '-DPXQ_RESERVE -DNP=2 -DNC=1 -DK=2 -DCAP=4'; do
    PM=\"\$PX -DLIB_PXQ_MP \$cfg\"
    check \"pxq \$cfg\"                                pass mpmc_cxx.cpp \$PM \$PXI || ok=1
    check \"control: lock that does not lock, \$cfg\"  fail mpmc_cxx.cpp \$PM -DPXQ_NOLOCK \$PXI || ok=1
    # MPMC takes the one lock on both sides: the lock orders every access, so
    # the library's own release/acquire (and its signal fences) cannot matter
    # there: no mutants, no NOSF run.
    case \$cfg in *PXQ_MPMC*) ;; *)
    check \"pxq \$cfg, NOSF\"                          pass mpmc_cxx.cpp \$PM \$NOSF \$PXI || ok=1
    check \"control: release -> relaxed, \$cfg\"       fail mpmc_cxx.cpp \$PM -I\$M/pxq-rel \$PXI || ok=1
    check \"control: acquire -> relaxed, \$cfg\"       fail mpmc_cxx.cpp \$PM -I\$M/pxq-acq \$PXI || ok=1
    ;; esac
    check \"probe FULL reachable, \$cfg\"              fail mpmc_cxx.cpp \$PM -DPROBE_FULL \$PXI || ok=1
    check \"probe EMPTY reachable, \$cfg\"             fail mpmc_cxx.cpp \$PM -DPROBE_EMPTY \$PXI || ok=1
  done
  check 'probe two reservations open: pxq -DPXQ_RESERVE -DCAP=4' fail mpmc_cxx.cpp \$PX -DLIB_PXQ_MP -DPXQ_RESERVE -DNP=2 -DNC=1 -DK=2 -DCAP=4 -DPROBE_TWO_OPEN \$PXI || ok=1
  exit \$ok
"
