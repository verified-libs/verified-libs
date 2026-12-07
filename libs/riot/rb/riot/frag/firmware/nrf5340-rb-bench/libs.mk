000200	WAVE2_OBJS += build/w2_riot_tsrb.o build/riot_tsrb.o
000840	RIOT_I = -I$(SHIM)/riot -I$(L)/riot/sys/include
000850	build/w2_riot_tsrb.o: $(W2)/adapter_riot_tsrb.c | build
000860		$(CC_LIB) $(CFLAGS) $(RIOT_I) -c $< -o $@
000870	build/riot_tsrb.o: $(L)/riot/sys/tsrb/tsrb.c | build
000880		$(CC_LIB) $(CFLAGS) $(RIOT_I) -c $< -o $@
