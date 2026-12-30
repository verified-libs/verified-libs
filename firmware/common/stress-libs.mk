# The rules of the stress images for the libraries' objects that ../nrf5340-rb-bench/libs.mk does not build: the bench's
# first adapters, its own rows' adapters (adapters_own) and the two-interrupt test's own. Every rule is its library's own
# line, so a tree without a library has none of its rules. Included after libs.mk by nrf5340-rb-stress (Makefile and
# Makefile_xcore) and rb-mp-stress, which set BENCH, LIBS, CC_LIB, CXX_LIB, CFLAGS and CXXFLAGS and have a "build"
# order-only target. An image uses the rules of the objects it links, no other.
CXXFLAGS += -I$(LIBS)/pxq-ringbuffer-cortex/RingBuffer_PackedState
build/adapter_pxq.o: $(BENCH)/adapter_pxq.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
# its two-core forms: behind the bench's locks, and with a lock that excludes the other core (the SIO spinlock on the RP2350 only)
build/own_pxq_xcore_mp.o: $(BENCH)/adapters_own/adapter_pxq_crosscore_mp.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
build/own_pxq_xcl.o: $(BENCH)/adapters_own/adapter_pxq_crosscore_lock.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -DPXQ_SIO=$(if $(filter rp2350,$(BOARD)),1,0) -c $< -o $@
# rb-mp-stress: its MPSC, SPMC and MPMC forms, and MPSC with reservations
build/adapters_mp.o: adapters_mp.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
# nrf5340-rb-stress, library 41 (Makefile_xcore): its two-core form
build/adapter_pxq_xcore.o: adapter_pxq_xcore.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
LWRB = $(LIBS)/lwrb/lwrb/src
CFLAGS += -I$(LWRB)/include
build/adapter_lwrb.o: $(BENCH)/adapter_lwrb.c $(BENCH)/bench.h | build
	$(CC_LIB) $(CFLAGS) -c $< -o $@
build/lwrb.o: $(LWRB)/lwrb/lwrb.c | build
	$(CC_LIB) $(CFLAGS) -c $< -o $@
build/own_lwrb_lock.o: $(BENCH)/adapters_own/adapter_lwrb_lock.c $(BENCH)/bench.h | build
	$(CC_LIB) $(CFLAGS) -c $< -o $@
build/adapter_anders.o: $(BENCH)/adapter_anders.c $(BENCH)/bench.h | build
	$(CC_LIB) $(CFLAGS) -I$(LIBS)/anders-ringbuffer -c $< -o $@
build/anders_ringbuffer.o: $(LIBS)/anders-ringbuffer/ringbuffer.c | build
	$(CC_LIB) $(CFLAGS) -I$(LIBS)/anders-ringbuffer -c $< -o $@
build/own_lockfree_bip.o: $(BENCH)/adapters_own/adapter_lockfree_bip.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXW2) $(LF_D) -I$(L)/lockfree-dnedic -c $< -o $@
# its MPMC queue (rb-mp-stress), with the settings its README gives for embedded
build/adapter_lockfree_mpmc.o: adapter_lockfree_mpmc.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(filter-out -ffreestanding,$(CXXFLAGS)) -DLOCKFREE_CACHE_COHERENT=false -DLOCKFREE_CACHELINE_LENGTH=64 -I$(LIBS)/lockfree-dnedic -c $< -o $@
build/own_deaod.o: $(BENCH)/adapters_own/adapter_deaod.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXW2) -I$(L)/deaod-spsc-queue/include -c $< -o $@
