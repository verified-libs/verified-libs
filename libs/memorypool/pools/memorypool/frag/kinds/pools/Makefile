000200	MPOOL := $(LIBS)/memorypool-head/src
000700	$(1)/adapter_memorypool.o: adapter_memorypool.cpp pool.h | $(1)
000710		g++ -std=c++17 -O2 -g $(WARN) $(2) -I. -I$(MPOOL) -c $$< -o $$@
001104	HOST_OBJS += adapter_memorypool.o
001420	# Our check of MemoryPool's only release v0.1.0 (README.md, "MemoryPool"), and the same at the head.
001430	memorypool-v010: | build/host
001440		g++ -std=c++17 -O0 -g -I$(LIBS)/memorypool/src checks/memorypool_v010.cpp -o build/host/mp_v010 && ./build/host/mp_v010
001450		g++ -std=c++17 -O0 -g -I$(MPOOL) checks/memorypool_v010.cpp -o build/host/mp_head && echo "-- at the head:" && ./build/host/mp_head
001460	.PHONY: memorypool-v010
