000340	WAVE2_OBJS += build/w2_rtthread_plain.o build/w2_rtthread_locked.o build/rtthread_ringbuffer.o
001810	# RT-Thread rt_ringbuffer (ringbuffer.c unchanged), minimal shims in shims/rtthread;
001820	# as shipped and with interrupts off around each call (as RT-Thread's serial driver).
001830	RTT_I = -I$(SHIM)/rtthread -I$(L)/rt-thread/components/drivers/include
001840	build/w2_rtthread_plain.o: $(W2)/adapter_rtthread_rb.c | build
001850		$(CC_LIB) $(CFLAGS) $(RTT_I) -c $< -o $@
001860	build/w2_rtthread_locked.o: $(W2)/adapter_rtthread_rb.c | build
001870		$(CC_LIB) $(CFLAGS) $(RTT_I) -DRTT_LOCKED=1 -c $< -o $@
001880	build/rtthread_ringbuffer.o: $(L)/rt-thread/components/drivers/ipc/ringbuffer.c | build
001890		$(CC_LIB) $(CFLAGS) $(RTT_I) -c $< -o $@
