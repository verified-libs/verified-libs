003000	build/adapter_anders.o: $(BENCH)/adapter_anders.c $(BENCH)/bench.h | build
003010		$(CC_LIB) $(CFLAGS) -I$(LIBS)/anders-ringbuffer -c $< -o $@
003020	build/anders_ringbuffer.o: $(LIBS)/anders-ringbuffer/ringbuffer.c | build
003030		$(CC_LIB) $(CFLAGS) -I$(LIBS)/anders-ringbuffer -c $< -o $@
