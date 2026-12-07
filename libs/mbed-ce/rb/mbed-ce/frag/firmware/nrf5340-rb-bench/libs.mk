000350	WAVE2_OBJS += build/w2_mbed_cb.o
001900	# Mbed CE CircularBuffer (header only), minimal shims in shims/mbed.
001910	build/w2_mbed_cb.o: $(W2)/adapter_mbed_cb.cpp | build
001920		$(CXX_LIB) $(CXXW2) -I$(SHIM)/mbed -I$(L)/mbed-ce/platform/include -c $< -o $@
