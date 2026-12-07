000320	WAVE2_OBJS += build/w2_arduino_plain.o
000330	WAVE2_OBJS += build/w2_arduino_safe.o
001750	ARD_I += -I$(L)/arduino-api
001760	ARD_I += -I$(L)/arduino-renesas/cores/arduino
001770	build/w2_arduino_plain.o: $(W2)/adapter_arduino_rb.cpp | build
001780		$(CXX_LIB) $(CXXW2) $(ARD_I) -c $< -o $@
001790	build/w2_arduino_safe.o: $(W2)/adapter_arduino_rb.cpp | build
001800		$(CXX_LIB) $(CXXW2) $(ARD_I) -DARDUINO_SAFE=1 -c $< -o $@
