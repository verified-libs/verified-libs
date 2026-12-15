000520	    # ETL headers include each other by relative path: copy the whole tree.
000530	    mkdir -p $M/etl-$k && cp -r ../../$LIBS/etl/include/etl $M/etl-$k/
000540	    mut etl $k $LIBS/etl/include/etl/queue_spsc_atomic.h etl/queue_spsc_atomic.h
000680-tools-04	    mkdir -p $M/etl_bip-$k && cp -r ../../$LIBS/etl/include/etl $M/etl_bip-$k/
000680-tools-05	    mut etl_bip $k $LIBS/etl/include/etl/bip_buffer_spsc_atomic.h etl/bip_buffer_spsc_atomic.h
000780	# ETL queue_mpmc_mutex control: a copy of ETL whose etl::mutex does not lock.
000790	rm -rf build/mpmc-nolock && mkdir -p build/mpmc-nolock && cp -r ../../$LIBS/etl/include/etl build/mpmc-nolock/
000800	python3 -I - build/mpmc-nolock/etl/mutex/mutex_gcc_sync.h <<'PY'
000810	import sys
000820	p = sys.argv[1]; s = open(p).read()
000830	old = "      while (__sync_lock_test_and_set(&flag, 1U))\n      {\n      }"
000840	assert old in s, "mutex patch did not apply"
000850	open(p, "w").write(s.replace(old, "      /* mutant: does not lock */"))
000860	PY
001340	  lib 'ETL queue_spsc_atomic 20.49.0'    ETL        spsc_cxx.cpp -I$LIBS/etl/include
001420-tools-02	  lib 'ETL bip_buffer_spsc_atomic 20.49.0' ETL_BIP spsc_cxx.cpp -I$LIBS/etl/include
001770	  blk 'ETL front(value) + pop()'           ETL_FRONT      block_cxx.cpp etl      no  '' -I$LIBS/etl/include
001780	  blk 'ETL empty() + front() ref + pop()'  ETL_FRONT_REF  block_cxx.cpp etl      no  '' -I$LIBS/etl/include
001830	  echo '== MPMC: ETL queue_mpmc_mutex, threads (mpmc_cxx.cpp)'
001840	  # Its documented mode: threads, the queue's own mutex (a spin lock on the
001850	  # __sync builtins; -DETL_NO_STD_MUTEX selects it, as on bare metal). 2+2
001860	  # threads do not finish in 20 min, so 2 producers + 1 consumer and
001870	  # 1 producer + 2 consumers, each with the no-lock control and probes.
001880	  EM=\"\$CXX -DETL_NO_STD_MUTEX -DLIB_ETL_MPMC\"
001890	  for cfg in '-DNP=2 -DNC=1 -DK=2' '-DNP=1 -DNC=2 -DK=4'; do
001900	    check \"ETL queue_mpmc_mutex 20.49.0, \$cfg\"         pass mpmc_cxx.cpp \$EM \$cfg -I$LIBS/etl/include || ok=1
001910	    check \"control: mutex that does not lock, \$cfg\"      fail mpmc_cxx.cpp \$EM \$cfg -Iverify/genmc/build/mpmc-nolock || ok=1
001920	    check \"probe FULL reachable, \$cfg\"                   fail mpmc_cxx.cpp \$EM \$cfg -DPROBE_FULL -I$LIBS/etl/include || ok=1
001930	    check \"probe EMPTY reachable, \$cfg\"                  fail mpmc_cxx.cpp \$EM \$cfg -DPROBE_EMPTY -I$LIBS/etl/include || ok=1
001940	  done
