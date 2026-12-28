000990	CXXFLAGS += -I$(LIBS)/pxq-ringbuffer-cortex/RingBuffer_PackedState
001000	build/adapter_pxq.o: $(BENCH)/adapter_pxq.cpp $(BENCH)/bench.h | build
001010		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
001020	# its two-core forms: behind the bench's locks, and with a lock that excludes the other core (the SIO spinlock on the RP2350 only)
001030	build/own_pxq_xcore_mp.o: $(BENCH)/adapters_own/adapter_pxq_crosscore_mp.cpp $(BENCH)/bench.h | build
001040		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
001050	build/own_pxq_xcl.o: $(BENCH)/adapters_own/adapter_pxq_crosscore_lock.cpp $(BENCH)/bench.h | build
001060		$(CXX_LIB) $(CXXFLAGS) -DPXQ_SIO=$(if $(filter rp2350,$(BOARD)),1,0) -c $< -o $@
001100	# rb-mp-stress: its MPSC, SPMC and MPMC forms, and MPSC with reservations
001110	build/adapters_mp.o: adapters_mp.cpp $(BENCH)/bench.h | build
001120		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
001130	# nrf5340-rb-stress, library 41 (Makefile_xcore): its two-core form
001140	build/adapter_pxq_xcore.o: adapter_pxq_xcore.cpp $(BENCH)/bench.h | build
001150		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
