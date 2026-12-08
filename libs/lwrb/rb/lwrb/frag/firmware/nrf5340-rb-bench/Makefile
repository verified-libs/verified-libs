000140	LWRB    = build/libs/lwrb/lwrb/src
000690	CFLAGS  += -I$(LWRB)/include
000770	OBJS += build/adapter_lwrb.o build/lwrb.o
001540	build/adapter_lwrb.o: adapter_lwrb.c bench.h
001550		$(CC_LIB) $(CFLAGS) -c $< -o $@
001560	build/lwrb.o: $(LWRB)/lwrb/lwrb.c
001570		$(CC_LIB) $(CFLAGS) -c $< -o $@
002750-lwrb-01	OWN_OBJS += build/own_lwrb_lock.o
002810-lwrb-01	build/own_lwrb_lock.o: adapters_own/adapter_lwrb_lock.c bench.h | build
002810-lwrb-02		$(CC_LIB) $(CFLAGS) -c $< -o $@
