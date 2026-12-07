000270	WAVE2_OBJS += build/w2_zephyr.o build/w2_zephyr_smp.o
001140	# Zephyr ring_buf (header only) with minimal Zephyr header shims; built twice:
001150	# Zephyr's single-core code, and as with CONFIG_SMP=y (2 CPUs).
001160	ZR_I = -I$(SHIM)/zephyr -I$(L)/zephyr-ringbuf/include
001170	build/w2_zephyr.o: $(W2)/adapter_zephyr.c | build
001180		$(CC_LIB) $(CFLAGS) $(ZR_I) -c $< -o $@
001190	build/w2_zephyr_smp.o: $(W2)/adapter_zephyr.c | build
001200		$(CC_LIB) $(CFLAGS) $(ZR_I) -DZEPHYR_RB_SMP=1 -c $< -o $@
