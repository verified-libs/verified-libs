000120	ETL   := $(LIBS)/etl/include
000580	$(1)/adapter_etl.o: adapter_etl.cpp pool.h | $(1)
000590		g++ -std=c++17 -O2 -g $(WARN) $(2) -I. -I$(ETL) -c $$< -o $$@
001120-etl-pool-01	HOST_OBJS += adapter_etl.o
