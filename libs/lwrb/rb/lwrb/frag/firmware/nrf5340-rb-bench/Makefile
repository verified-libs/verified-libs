000140	LWRB    = build/libs/lwrb/lwrb/src
000690	CFLAGS  += -I$(LWRB)/include
000770	OBJS += build/adapter_lwrb.o build/lwrb.o
001540	build/adapter_lwrb.o: adapter_lwrb.c bench.h
001550		$(CC_LIB) $(CFLAGS) -c $< -o $@
001560	build/lwrb.o: $(LWRB)/lwrb/lwrb.c
001570		$(CC_LIB) $(CFLAGS) -c $< -o $@
