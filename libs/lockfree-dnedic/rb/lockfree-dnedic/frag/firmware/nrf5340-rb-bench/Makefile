000900	OBJS += build/mp_lockfree_mpmc.o
000930	build/mp_lockfree_mpmc.o: ../rb-mp-stress/adapter_lockfree_mpmc.cpp bench.h | build
000940		$(CXX_LIB) $(CXXW2) $(LF_D) -I. -I$(L)/lockfree-dnedic -c $< -o $@
002750-lockfree-dnedic-01	OWN_OBJS += build/own_lockfree_bip.o
002810-lockfree-dnedic-01	build/own_lockfree_bip.o: adapters_own/adapter_lockfree_bip.cpp bench.h | build
002810-lockfree-dnedic-02		$(CXX_LIB) $(CXXW2) $(LF_D) -I$(L)/lockfree-dnedic -c $< -o $@
