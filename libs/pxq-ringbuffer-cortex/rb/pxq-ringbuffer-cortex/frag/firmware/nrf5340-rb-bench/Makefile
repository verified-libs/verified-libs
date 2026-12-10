000130	PXQ     = build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState
000710	CXXFLAGS += -I$(PXQ)
000760	OBJS += build/adapter_pxq.o
000890	OBJS += build/mp_pxq.o
000910	build/mp_pxq.o: adapters_mp/adapter_pxq_mp.cpp bench.h | build
000920		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
001520	build/adapter_pxq.o: adapter_pxq.cpp bench.h
001530		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
002740	OWN_OBJS += build/own_pxq_xcore.o
002780	build/own_pxq_xcore.o: adapters_own/adapter_pxq_crosscore.cpp bench.h | build
002790		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
002750-pxq-ringbuffer-cortex-01	OWN_OBJS += build/own_pxq_xcore_mp.o
002750-pxq-ringbuffer-cortex-02	OWN_OBJS += build/own_pxq_xcl.o
002810-pxq-ringbuffer-cortex-01	build/own_pxq_xcore_mp.o: adapters_own/adapter_pxq_crosscore_mp.cpp bench.h | build
002810-pxq-ringbuffer-cortex-02		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
002810-pxq-ringbuffer-cortex-03	# the two-core forms with a cross-core lock; the SIO spinlock is the RP2350's (PXQ_SIO=1 there only)
002810-pxq-ringbuffer-cortex-04	build/own_pxq_xcl.o: adapters_own/adapter_pxq_crosscore_lock.cpp bench.h | build
002810-pxq-ringbuffer-cortex-05		$(CXX_LIB) $(CXXFLAGS) -DPXQ_SIO=$(if $(filter rp2350,$(BOARD)),1,0) -c $< -o $@
