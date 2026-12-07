000240	WAVE2_OBJS += build/w2_polycratia.o
001030	# polycratia uses try/catch: needs exceptions.
001040	build/w2_polycratia.o: $(W2)/adapter_polycratia.cpp | build
001050		$(CXX_LIB) $(filter-out -fno-exceptions,$(CXXW2)) -fexceptions -I$(L)/polycratia-spscring/include -c $< -o $@
