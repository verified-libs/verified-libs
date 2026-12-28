001000	build/adapter_pxq.o: $(BENCH)/adapter_pxq.cpp $(BENCH)/bench.h | build
001010		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
001020	# its two-core forms: behind the bench's locks, and with a lock that excludes the other core (the SIO spinlock on the RP2350 only)
001030	build/own_pxq_xcore_mp.o: $(BENCH)/adapters_own/adapter_pxq_crosscore_mp.cpp $(BENCH)/bench.h | build
001040		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
001050	build/own_pxq_xcl.o: $(BENCH)/adapters_own/adapter_pxq_crosscore_lock.cpp $(BENCH)/bench.h | build
001060		$(CXX_LIB) $(CXXFLAGS) -DPXQ_SIO=$(if $(filter rp2350,$(BOARD)),1,0) -c $< -o $@
