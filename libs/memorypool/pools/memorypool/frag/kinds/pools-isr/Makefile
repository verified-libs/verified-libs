000250	MPOOL := $(LIBS)/memorypool-head/src
000464	OBJS += $(B)/adapter_memorypool.o
001310	# MemoryPool as on the boards: no std::mutex (no_gthreads.h)
001320	$(B)/adapter_memorypool.o: $(K)/adapter_memorypool.cpp no_gthreads.h | $(B)
001330		$(CXX) -include no_gthreads.h -I$(MPOOL) -c $< -o $@
