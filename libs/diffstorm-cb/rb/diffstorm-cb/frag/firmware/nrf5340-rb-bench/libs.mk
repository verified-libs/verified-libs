000190	WAVE2_OBJS += build/w2_diffstorm.o build/diffstorm_cb.o
000750	DS_I  = -I$(L)/diffstorm-cb/src
000760	build/w2_diffstorm.o: $(W2)/adapter_diffstorm.c | build
000770		$(CC_LIB) $(CFLAGS) $(DS_I) -c $< -o $@
000780	# cb.c calls nanosleep() (POSIX) in its timeout helpers, which newlib does not
000790	# declare; a prototype comes from shims/diffstorm/nanosleep.h. Those helpers
000800	# are unused here and removed by --gc-sections.
000810	build/diffstorm_cb.o: $(L)/diffstorm-cb/src/cb.c | build
000820		$(CC_LIB) $(CFLAGS) -include $(SHIM)/diffstorm/nanosleep.h $(DS_I) -c $< -o $@
