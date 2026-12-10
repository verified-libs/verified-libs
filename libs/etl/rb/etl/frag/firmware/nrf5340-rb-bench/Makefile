000170	ETL     = build/libs/etl/include
000800	OBJS += build/adapter_etl.o
001640	# ETL pulls in hosted STL headers (<cmath> etc.), so no -ffreestanding here.
001650	build/adapter_etl.o: adapter_etl.cpp bench.h
001660		$(CXX_LIB) $(filter-out -ffreestanding,$(CXXFLAGS)) -I$(ETL) -c $< -o $@
002750	OWN_OBJS += build/own_etl_mp.o
002800	build/own_etl_mp.o: adapters_own/adapter_etl_mp.cpp bench.h | build
002810		$(CXX_LIB) $(CXXW2) -I$(L)/etl/include -c $< -o $@
002750-etl-01	OWN_OBJS += build/own_etl_bip.o
002810-etl-01	build/own_etl_bip.o: adapters_own/adapter_etl_bip.cpp bench.h | build
002810-etl-02		$(CXX_LIB) $(CXXW2) -I$(L)/etl/include -c $< -o $@
