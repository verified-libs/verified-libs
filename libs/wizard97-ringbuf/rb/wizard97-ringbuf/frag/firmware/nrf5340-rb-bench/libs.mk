000230	WAVE2_OBJS += build/w2_wizard97_plain.o build/w2_wizard97_primask.o
000990	build/w2_wizard97_plain.o: $(W2)/adapter_wizard97_plain.cpp | build
001000		$(CXX_LIB) $(CXXW2) -I$(L)/wizard97-ringbuf -c $< -o $@
001010	build/w2_wizard97_primask.o: $(W2)/adapter_wizard97_primask.cpp | build
001020		$(CXX_LIB) $(CXXW2) -I$(L)/wizard97-ringbuf -c $< -o $@
