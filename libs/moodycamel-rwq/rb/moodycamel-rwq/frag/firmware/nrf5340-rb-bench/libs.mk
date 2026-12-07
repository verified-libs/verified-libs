000360	WAVE2_OBJS += build/w2_moodycamel.o
001930	# moodycamel ReaderWriterQueue (header only); blocks from the bench heap;
001950	build/w2_moodycamel.o: $(W2)/adapter_moodycamel.cpp | build
001960		$(CXX_LIB) $(CXXW2) -DFREERTOS -I$(SHIM)/moodycamel -I$(L)/moodycamel-rwq -c $< -o $@
