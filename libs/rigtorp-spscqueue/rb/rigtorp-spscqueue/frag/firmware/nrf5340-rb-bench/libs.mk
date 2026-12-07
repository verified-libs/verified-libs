000220	WAVE2_OBJS += build/w2_rigtorp.o
000970	build/w2_rigtorp.o: $(W2)/adapter_rigtorp.cpp | build
000980		$(CXX_LIB) $(CXXW2) -I$(L)/rigtorp-spscqueue/include -c $< -o $@
