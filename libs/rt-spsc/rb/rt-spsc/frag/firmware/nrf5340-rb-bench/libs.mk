000250	WAVE2_OBJS += build/w2_rtspsc.o
001400	build/w2_rtspsc.o: $(W2)/adapter_rtspsc.cpp | build
001410		$(CXX_LIB) $(CXXW2) -I$(L)/rt-spsc/include -c $< -o $@
