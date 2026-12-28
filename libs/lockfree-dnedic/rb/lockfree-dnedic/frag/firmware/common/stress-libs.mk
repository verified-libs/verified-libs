007000	build/own_lockfree_bip.o: $(BENCH)/adapters_own/adapter_lockfree_bip.cpp $(BENCH)/bench.h | build
007010		$(CXX_LIB) $(CXXW2) $(LF_D) -I$(L)/lockfree-dnedic -c $< -o $@
007020	# its MPMC queue (rb-mp-stress), with the settings its README gives for embedded
007030	build/adapter_lockfree_mpmc.o: adapter_lockfree_mpmc.cpp $(BENCH)/bench.h | build
007040		$(CXX_LIB) $(filter-out -ffreestanding,$(CXXFLAGS)) -DLOCKFREE_CACHE_COHERENT=false -DLOCKFREE_CACHELINE_LENGTH=64 -I$(LIBS)/lockfree-dnedic -c $< -o $@
