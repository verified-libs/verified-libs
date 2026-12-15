000190	WAVE2_OBJS += build/w2_diffstorm.o build/diffstorm_cb.o
000750	DS_I  = -I$(L)/diffstorm-cb/src
000760	build/w2_diffstorm.o: $(W2)/adapter_diffstorm.c | build
000770		$(CC_LIB) $(CFLAGS) $(DS_I) -c $< -o $@
000780	# cb.c calls nanosleep() (POSIX) in its timeout helpers, which newlib does not
000790	# declare; a prototype comes from shims/diffstorm/nanosleep.h. Those helpers
000800	# are unused here and removed by --gc-sections.
000810	build/diffstorm_cb.o: $(L)/diffstorm-cb/src/cb.c | build
000820		$(CC_LIB) $(CFLAGS) -include $(SHIM)/diffstorm/nanosleep.h $(DS_I) -c $< -o $@
001980	SC_OBJS += build/sc_diffstorm_pm1.o build/sc_diffstorm_pm2.o
001990	# diffstorm/cb in its performance modes 1 and 2: cb.c compiled inside each adapter (renamed), with the shim of the default build.
002000	build/sc_diffstorm_pm1.o: $(SC)/adapter_diffstorm_pm1.c | build
002010		$(CC_LIB) $(CFLAGS) -include $(SHIM)/diffstorm/nanosleep.h $(DS_I) -I$(L)/diffstorm-cb/src -c $< -o $@
002020	build/sc_diffstorm_pm2.o: $(SC)/adapter_diffstorm_pm2.c | build
002030		$(CC_LIB) $(CFLAGS) -include $(SHIM)/diffstorm/nanosleep.h $(DS_I) -I$(L)/diffstorm-cb/src -c $< -o $@
