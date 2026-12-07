000280	WAVE2_OBJS += build/w2_lockfree.o
001340	build/w2_lockfree.o: $(W2)/adapter_lockfree.cpp | build
001350		$(CXX_LIB) $(CXXW2) $(LF_D) -I$(L)/lockfree-dnedic -c $< -o $@
