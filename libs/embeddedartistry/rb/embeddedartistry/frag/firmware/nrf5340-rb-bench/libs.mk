000150	WAVE2_OBJS += build/w2_ea_cbuf.o build/ea_circular_buffer.o
000460	EA_I  = -I$(L)/embeddedartistry/examples/c/circular_buffer
000470	build/w2_ea_cbuf.o: $(W2)/adapter_ea_cbuf.c | build
000480		$(CC_LIB) $(CFLAGS) $(EA_I) -c $< -o $@
000490	build/ea_circular_buffer.o: $(L)/embeddedartistry/examples/c/circular_buffer/circular_buffer_no_modulo_threadsafe.c | build
000500		$(CC_LIB) $(CFLAGS) $(EA_I) -c $< -o $@
001480	SC_OBJS += build/sc_ea_plain.o
001550	build/sc_ea_plain.o: $(SC)/adapter_ea_cbuf_plain.c | build
001560		$(CC_LIB) $(CFLAGS) $(EA_I) -c $< -o $@
