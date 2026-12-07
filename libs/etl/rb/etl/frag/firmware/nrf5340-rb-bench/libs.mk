000290	WAVE2_OBJS += build/w2_etl_locked.o
001360	# ETL queue_spsc_locked (same ETL as ../adapter_etl.cpp)
001370	build/w2_etl_locked.o: $(W2)/adapter_etl_locked.cpp | build
001380		$(CXX_LIB) $(CXXW2) -I$(L)/etl/include -c $< -o $@
001490	SC_OBJS += build/sc_etl_queue.o
001570	build/sc_etl_queue.o: $(SC)/adapter_etl_queue.cpp | build
001580		$(CXX_LIB) $(CXXW2) -I$(L)/etl/include -c $< -o $@
