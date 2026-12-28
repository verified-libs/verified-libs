008000	build/own_deaod.o: $(BENCH)/adapters_own/adapter_deaod.cpp $(BENCH)/bench.h | build
008010		$(CXX_LIB) $(CXXW2) -I$(L)/deaod-spsc-queue/include -c $< -o $@
