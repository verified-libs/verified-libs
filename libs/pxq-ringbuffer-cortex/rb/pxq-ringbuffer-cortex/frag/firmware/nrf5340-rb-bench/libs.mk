001460	SC_OBJS += build/sc_pxq_none.o
001500	build/sc_pxq_none.o: $(SC)/adapter_pxq_none.cpp | build
001510		$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
