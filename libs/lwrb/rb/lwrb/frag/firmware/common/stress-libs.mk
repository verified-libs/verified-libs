001980	LWRB = $(LIBS)/lwrb/lwrb/src
001990	CFLAGS += -I$(LWRB)/include
002000	build/adapter_lwrb.o: $(BENCH)/adapter_lwrb.c $(BENCH)/bench.h | build
002010		$(CC_LIB) $(CFLAGS) -c $< -o $@
002020	build/lwrb.o: $(LWRB)/lwrb/lwrb.c | build
002030		$(CC_LIB) $(CFLAGS) -c $< -o $@
002040	build/own_lwrb_lock.o: $(BENCH)/adapters_own/adapter_lwrb_lock.c $(BENCH)/bench.h | build
002050		$(CC_LIB) $(CFLAGS) -c $< -o $@
