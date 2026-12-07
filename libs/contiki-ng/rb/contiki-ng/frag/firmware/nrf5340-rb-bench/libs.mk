000210	WAVE2_OBJS += build/w2_contiki.o build/contiki_ringbuf.o
000900	CK_I  = -I$(SHIM)/contiki -I$(L)/contiki-ng/os
000910	build/w2_contiki.o: $(W2)/adapter_contiki.c | build
000920		$(CC_LIB) $(CFLAGS) $(CK_I) -c $< -o $@
000930	build/contiki_ringbuf.o: $(L)/contiki-ng/os/lib/ringbuf.c | build
000940		$(CC_LIB) $(CFLAGS) $(CK_I) -c $< -o $@
