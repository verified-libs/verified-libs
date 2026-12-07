000900	OBJS += build/mp_lockfree_mpmc.o
000930	build/mp_lockfree_mpmc.o: ../rb-mp-stress/adapter_lockfree_mpmc.cpp bench.h | build
000940		$(CXX_LIB) $(CXXW2) $(LF_D) -I. -I$(L)/lockfree-dnedic -c $< -o $@
