000300	WAVE2_OBJS += build/w2_freertos_sb.o build/freertos_stream_buffer.o build/freertos_shim.o
001210	# FreeRTOS stream buffer: the kernel's stream_buffer.c with the minimal
001220	# config/port/task-stub shim in shims/freertos (no scheduler).
001230	FRS_I = -I$(SHIM)/freertos -I$(L)/freertos-kernel/include
001240	build/w2_freertos_sb.o: $(W2)/adapter_freertos_sb.c | build
001250		$(CC_LIB) $(CFLAGS) $(FRS_I) -c $< -o $@
001260	build/freertos_stream_buffer.o: $(L)/freertos-kernel/stream_buffer.c | build
001270		$(CC_LIB) $(CFLAGS) $(FRS_I) -c $< -o $@
001280	build/freertos_shim.o: $(SHIM)/freertos/freertos_shim.c | build
001290		$(CC_LIB) $(CFLAGS) $(FRS_I) -c $< -o $@
