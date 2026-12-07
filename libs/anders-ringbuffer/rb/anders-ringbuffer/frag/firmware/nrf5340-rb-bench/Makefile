000150	ANDERS  = build/libs/anders-ringbuffer
000780	OBJS += build/adapter_anders.o build/anders_ringbuffer.o
001580	build/adapter_anders.o: adapter_anders.c bench.h
001590		$(CC_LIB) $(CFLAGS) -I$(ANDERS) -c $< -o $@
001600	build/anders_ringbuffer.o: $(ANDERS)/ringbuffer.c
001610		$(CC_LIB) $(CFLAGS) -I$(ANDERS) -c $< -o $@
