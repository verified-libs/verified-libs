000680	    mut pxq $k $LIBS/pxq-ringbuffer-cortex/RingBuffer_PackedState/RingBuffer_PackedState.h RingBuffer_PackedState.h
000710	# pxq with its two signal fences removed: what they mean between two threads in
000720	# C/C++ (nothing). GenMC takes a signal fence as a thread fence (signal_fence.c),
000730	# so this copy is the model by the standard (README, pxq).
000740	mkdir -p $M/pxq-nosf
000750	sed 's/__atomic_signal_fence([^)]*)/((void)0)/g' "../../$LIBS/pxq-ringbuffer-cortex/RingBuffer_PackedState/RingBuffer_PackedState.h" > $M/pxq-nosf/RingBuffer_PackedState.h
000760	[ "$(grep -c '((void)0)' $M/pxq-nosf/RingBuffer_PackedState.h)" = 2 ] || { echo "pxq-nosf: expected 2 signal fences" >&2; exit 1; }
002090	  echo '== pxq RingBuffer_PackedState 1.7.0 6cd6a76, two cores (CrossCore), host build: relaxed atomics + acquire/release'
002100	  # Host threads are two cores in pxq's README: Topology::CrossCore<...>, with
002110	  # a lock that excludes the other thread where a side is guarded
002120	  # (pxq_genmc.h). The atomics build (RB_ATOMIC_INDEX 1: hosts and Thumb-2
002130	  # cores); the volatile build of Cortex-M0/M0+/M23 is not checked here.
002140	  # RB_THREAD_SANITIZER=1: the library's mode for analysis tools (two 16-bit
002150	  # loads instead of one 32-bit load over both fields).
002160	  PX=\"-std=c++20 -fno-exceptions -Wno-unknown-attributes -Iverify/genmc/shims -DRB_THREAD_SANITIZER=1 -DRB_COPY_LOOP_MAX=255\"
002170	  PXI=-I$LIBS/pxq-ringbuffer-cortex/RingBuffer_PackedState
002180	  check 'pxq CrossCore<SPSC> push/pop'                       pass spsc_cxx.cpp \$PX -DLIB_PXQ \$PXI || ok=1
002190	  check 'control: pxq release -> relaxed'                    fail spsc_cxx.cpp \$PX -DLIB_PXQ -I\$M/pxq-rel \$PXI || ok=1
002200	  check 'control: pxq acquire -> relaxed'                    fail spsc_cxx.cpp \$PX -DLIB_PXQ -I\$M/pxq-acq \$PXI || ok=1
002210	  # GenMC takes a signal fence as a thread fence: signal_fence.c passes with
002220	  # them, fails without. So every passing pxq check runs once more on the copy
002230	  # without them (NOSF, the standard's meaning), and the two one-core controls
002240	  # run only on that copy: as is, their signal fences would make them pass.
002250	  NOSF=-I\$M/pxq-nosf
002280	  check 'pxq CrossCore<SPSC>, NOSF'                          pass spsc_cxx.cpp \$PX -DLIB_PXQ \$NOSF \$PXI || ok=1
002290	  check 'control: pxq SPSC<> (one core), two threads, NOSF'  fail spsc_cxx.cpp \$PX -DLIB_PXQ -DPXQ_PLAIN_SPSC \$NOSF \$PXI || ok=1
002300	  check 'control: pxq CrossCore<SPSC, Dmb::Off>, NOSF'       fail spsc_cxx.cpp \$PX -DLIB_PXQ -DPXQ_DMB_OFF \$NOSF \$PXI || ok=1
002310	  for v in PXQ_N PXQ_ZC PXQ_PEEK; do
002320	    probes=yes; bounds=\"\$BIG\"; [ \$v = PXQ_PEEK ] && { probes=no; bounds=''; }
002330	    check \"pxq \$v\"                               pass block_cxx.cpp \$PX \$bounds -DLIB_\$v \$PXI || ok=1
002340	    check \"pxq \$v, NOSF\"                         pass block_cxx.cpp \$PX \$bounds -DLIB_\$v \$NOSF \$PXI || ok=1
002350	    check \"control: pxq \$v, release -> relaxed\"  fail block_cxx.cpp \$PX \$bounds -DLIB_\$v -I\$M/pxq-rel \$PXI || ok=1
002360	    check \"control: pxq \$v, acquire -> relaxed\"  fail block_cxx.cpp \$PX \$bounds -DLIB_\$v -I\$M/pxq-acq \$PXI || ok=1
002370	    if [ \$probes = yes ]; then
002380	      for pr in FULL PARTIAL_W EMPTY PARTIAL_R; do
002390	        check \"probe \$pr reachable: pxq \$v\"       fail block_cxx.cpp \$PX \$bounds -DLIB_\$v -DPROBE_\$pr \$PXI || ok=1
002400	      done
002410	    fi
002420	  done
002430	  for cfg in '-DPXQ_MPSC -DNP=2 -DNC=1 -DK=2' '-DPXQ_SPMC -DNP=1 -DNC=2 -DK=4' '-DPXQ_MPMC -DNP=2 -DNC=1 -DK=2' '-DPXQ_MPMC -DNP=1 -DNC=2 -DK=4' '-DPXQ_RESERVE -DNP=2 -DNC=1 -DK=2 -DCAP=4'; do
002440	    PM=\"\$PX -DLIB_PXQ_MP \$cfg\"
002450	    check \"pxq \$cfg\"                                pass mpmc_cxx.cpp \$PM \$PXI || ok=1
002460	    check \"control: lock that does not lock, \$cfg\"  fail mpmc_cxx.cpp \$PM -DPXQ_NOLOCK \$PXI || ok=1
002470	    # MPMC takes the one lock on both sides: the lock orders every access, so
002480	    # the library's own release/acquire (and its signal fences) cannot matter
002490	    # there: no mutants, no NOSF run.
002500	    case \$cfg in *PXQ_MPMC*) ;; *)
002510	    check \"pxq \$cfg, NOSF\"                          pass mpmc_cxx.cpp \$PM \$NOSF \$PXI || ok=1
002520	    check \"control: release -> relaxed, \$cfg\"       fail mpmc_cxx.cpp \$PM -I\$M/pxq-rel \$PXI || ok=1
002530	    check \"control: acquire -> relaxed, \$cfg\"       fail mpmc_cxx.cpp \$PM -I\$M/pxq-acq \$PXI || ok=1
002540	    ;; esac
002550	    check \"probe FULL reachable, \$cfg\"              fail mpmc_cxx.cpp \$PM -DPROBE_FULL \$PXI || ok=1
002560	    check \"probe EMPTY reachable, \$cfg\"             fail mpmc_cxx.cpp \$PM -DPROBE_EMPTY \$PXI || ok=1
002570	  done
002580	  check 'probe two reservations open: pxq -DPXQ_RESERVE -DCAP=4' fail mpmc_cxx.cpp \$PX -DLIB_PXQ_MP -DPXQ_RESERVE -DNP=2 -DNC=1 -DK=2 -DCAP=4 -DPROBE_TWO_OPEN \$PXI || ok=1
