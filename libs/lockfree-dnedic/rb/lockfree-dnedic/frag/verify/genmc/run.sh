000630	    # lockfree's headers include each other by relative path: copy the tree.
000640	    mkdir -p $M/lockfree-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lockfree-$k/
000650	    mut lockfree $k $LIBS/lockfree-dnedic/lockfree/spsc/ring_buf_impl.hpp lockfree/spsc/ring_buf_impl.hpp
000660	    mkdir -p $M/lfmpmc-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lfmpmc-$k/
000670-lockfree-dnedic-01	    # mpmc::Queue 3.0.2 has no release of its own: its compare-and-swaps are acq_rel, its loads acquire. rel: the release half
000670-lockfree-dnedic-02	    # of every compare-and-swap away; acq: the acquire half of all of them and of every load away
000670-lockfree-dnedic-03	    lfs='s/memory_order_acq_rel/memory_order_acquire/g'; [ $k = rel ] || lfs='s/memory_order_acq_rel/memory_order_release/g; s/memory_order_acquire/memory_order_relaxed/g'
000670-lockfree-dnedic-04	    sed "$lfs" ../../$LIBS/lockfree-dnedic/lockfree/mpmc/queue_impl.hpp > $M/lfmpmc-$k/lockfree/mpmc/queue_impl.hpp
000670-lockfree-dnedic-05	    ! cmp -s ../../$LIBS/lockfree-dnedic/lockfree/mpmc/queue_impl.hpp $M/lfmpmc-$k/lockfree/mpmc/queue_impl.hpp || { echo "mutant lfmpmc-$k: no change" >&2; exit 1; }
000680-tools-02	    mkdir -p $M/lockfree_bip-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lockfree_bip-$k/
000680-tools-03	    mut lockfree_bip $k $LIBS/lockfree-dnedic/lockfree/spsc/bipartite_buf_impl.hpp lockfree/spsc/bipartite_buf_impl.hpp
001420	  lib 'DNedic lockfree $(pin lockfree-dnedic) spsc::RingBuf' LOCKFREE  spsc_cxx.cpp -I$LIBS/lockfree-dnedic
001420-tools-01	  lib 'DNedic lockfree $(pin lockfree-dnedic) spsc::BipartiteBuf' LOCKFREE_BIP spsc_cxx.cpp -I$LIBS/lockfree-dnedic
001820	  blk 'lockfree RingBuf bulk Write/Read'    LOCKFREE_BULK  block_cxx.cpp lockfree yes \"\$BIG\" -I$LIBS/lockfree-dnedic
001950-lockfree-dnedic-01	  echo '== MPMC: DNedic lockfree $(pin lockfree-dnedic) mpmc::Queue, threads (mpmc_cxx.cpp)'
001950-lockfree-dnedic-02	  # Lock-free (3.0.2: a queue of free and one of ready indices, compare-and-swap on their slots and counters). Its capacity
001950-lockfree-dnedic-03	  # must be a power of 2 above 2, so CAP=4. A call takes more steps than in 3.0.1, so K is smaller: 2+1 with K=3 did not
001950-lockfree-dnedic-04	  # finish in 20 minutes. The full queue is reached with values inside before the threads start (LFM_FILL), the end of the
001950-lockfree-dnedic-05	  # ring with counters that start further on (LFM_START). A call that returns false has at most helped another one's counter on, so RETRY=1 where 2 is long.
001950-lockfree-dnedic-06	  LM=\"\$CXX -DLIB_LOCKFREE_MPMC -DCAP=4\"
001950-lockfree-dnedic-07	  lfm() {  # label with its scenario, bounds
001950-lockfree-dnedic-08	    check \"lockfree mpmc::Queue $(pin lockfree-dnedic), \$1\" pass mpmc_cxx.cpp \$LM \$2 -I$LIBS/lockfree-dnedic || ok=1
001950-lockfree-dnedic-09	  }
001950-lockfree-dnedic-10	  lfm '2 producers, 1 consumer {DNedic lockfree mpmc::Queue (C++) | MPSC | 1 | 2 producers, 1 consumer}' '-DNP=2 -DNC=1 -DK=2 -DRETRY=1 -DLFM_START=3'
001950-lockfree-dnedic-11	  lfm '2 producers at a full queue {DNedic lockfree mpmc::Queue (C++) | MPSC | 1 | 2 producers at a full queue}' '-DNP=2 -DNC=1 -DK=1 -DRETRY=2 -DLFM_FILL=4'
001950-lockfree-dnedic-12	  lfm '1 producer, 2 consumers {DNedic lockfree mpmc::Queue (C++) | SPMC | 1 | 1 producer, 2 consumers}' '-DNP=1 -DNC=2 -DK=4 -DRETRY=1 -DLFM_START=3'
001950-lockfree-dnedic-13	  lfm '2 producers, 2 consumers {DNedic lockfree mpmc::Queue (C++) | MPMC | 1 | 2 producers, 2 consumers}' '-DNP=2 -DNC=2 -DK=1 -DRETRY=2 -DLFM_START=3'
001950-lockfree-dnedic-14	  # no push may say full while a slot is free, no pop empty while a value is inside (3.0.1 fails both)
001950-lockfree-dnedic-15	  lfm 'no push refused with a slot free {DNedic lockfree mpmc::Queue (C++) | MPSC | 1 | no push refused with a slot free}' '-DNP=2 -DNC=1 -DK=2 -DRETRY=1 -DPROBE_FULL'
001950-lockfree-dnedic-16	  lfm 'no pop refused with a value inside {DNedic lockfree mpmc::Queue (C++) | SPMC | 1 | no pop refused with a value inside}' '-DNP=1 -DNC=2 -DK=4 -DRETRY=1 -DLFM_PREPUSH -DPROBE_EMPTY'
001950-lockfree-dnedic-17	  for cfg in '-DNP=2 -DNC=1 -DK=1' '-DNP=1 -DNC=2 -DK=2' '-DNP=2 -DNC=2 -DK=1'; do
001950-lockfree-dnedic-18	    check \"control: lockfree mpmc, no release, \$cfg\" fail mpmc_cxx.cpp \$LM -DRETRY=1 \$cfg -I\$M/lfmpmc-rel || ok=1
001950-lockfree-dnedic-19	    check \"control: lockfree mpmc, no acquire, \$cfg\" fail mpmc_cxx.cpp \$LM -DRETRY=1 \$cfg -I\$M/lfmpmc-acq || ok=1
001950-lockfree-dnedic-20	  done
001950-lockfree-dnedic-21	  check 'probe FULL reachable, lockfree mpmc, 2 producers at a full queue' fail mpmc_cxx.cpp \$LM -DNP=2 -DNC=1 -DK=1 -DRETRY=2 -DLFM_FILL=4 -DPROBE_FULL -I$LIBS/lockfree-dnedic || ok=1
001950-lockfree-dnedic-22	  check 'probe EMPTY reachable, lockfree mpmc, 2 producers, 2 consumers' fail mpmc_cxx.cpp \$LM -DNP=2 -DNC=2 -DK=1 -DRETRY=1 -DPROBE_EMPTY -I$LIBS/lockfree-dnedic || ok=1
