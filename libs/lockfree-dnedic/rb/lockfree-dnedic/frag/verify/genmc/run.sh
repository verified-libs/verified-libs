000630	    # lockfree's headers include each other by relative path: copy the tree.
000640	    mkdir -p $M/lockfree-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lockfree-$k/
000650	    mut lockfree $k $LIBS/lockfree-dnedic/lockfree/spsc/ring_buf_impl.hpp lockfree/spsc/ring_buf_impl.hpp
000660	    mkdir -p $M/lfmpmc-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lfmpmc-$k/
000670	    mut lfmpmc $k $LIBS/lockfree-dnedic/lockfree/mpmc/queue_impl.hpp lockfree/mpmc/queue_impl.hpp
000680-tools-02	    mkdir -p $M/lockfree_bip-$k && cp -r ../../$LIBS/lockfree-dnedic/lockfree $M/lockfree_bip-$k/
000680-tools-03	    mut lockfree_bip $k $LIBS/lockfree-dnedic/lockfree/spsc/bipartite_buf_impl.hpp lockfree/spsc/bipartite_buf_impl.hpp
001420	  lib 'DNedic lockfree 3.0.1 spsc::RingBuf' LOCKFREE  spsc_cxx.cpp -I$LIBS/lockfree-dnedic
001420-tools-01	  lib 'DNedic lockfree 3.0.1 spsc::BipartiteBuf' LOCKFREE_BIP spsc_cxx.cpp -I$LIBS/lockfree-dnedic
001820	  blk 'lockfree RingBuf bulk Write/Read'    LOCKFREE_BULK  block_cxx.cpp lockfree yes \"\$BIG\" -I$LIBS/lockfree-dnedic
001950	  echo '== MPMC: DNedic lockfree 3.0.1 mpmc::Queue, threads (mpmc_cxx.cpp)'
001960	  # Lock-free (CAS on the read/write counters, a per-slot sequence count).
001970	  # Its capacity must be a power of 2 above 2, so CAP=4; K is chosen so the
001980	  # queue still runs full (6 values). RETRY=2: with 3 the 2+1 and 1+2 runs
001990	  # did not finish in 40 min. Push also returns false while another producer
002000	  # is writing the slot (not only when full); the retries cover that.
002010	  LM=\"\$CXX -DLIB_LOCKFREE_MPMC -DCAP=4 -DRETRY=2\"
002020	  for cfg in '-DNP=2 -DNC=1 -DK=3' '-DNP=1 -DNC=2 -DK=6'; do
002030	    check \"lockfree mpmc::Queue 3.0.1, \$cfg\"            pass mpmc_cxx.cpp \$LM \$cfg -I$LIBS/lockfree-dnedic || ok=1
002040	    check \"control: lockfree mpmc release -> relaxed, \$cfg\" fail mpmc_cxx.cpp \$LM \$cfg -I\$M/lfmpmc-rel || ok=1
002050	    check \"control: lockfree mpmc acquire -> relaxed, \$cfg\" fail mpmc_cxx.cpp \$LM \$cfg -I\$M/lfmpmc-acq || ok=1
002060	    check \"probe FULL reachable, lockfree, \$cfg\"         fail mpmc_cxx.cpp \$LM \$cfg -DPROBE_FULL -I$LIBS/lockfree-dnedic || ok=1
002070	    check \"probe EMPTY reachable, lockfree, \$cfg\"        fail mpmc_cxx.cpp \$LM \$cfg -DPROBE_EMPTY -I$LIBS/lockfree-dnedic || ok=1
002080	  done
