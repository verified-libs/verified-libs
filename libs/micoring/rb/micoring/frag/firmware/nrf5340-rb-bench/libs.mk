000170	WAVE2_OBJS += build/w2_micoring.o build/micoring_mring.o
000600	# micoring in its SPSC mode: generated config first on the include path.
000610	# Without it the include path would fall back to the library's default
000620	# header (single-context mode) and build the wrong mode without a word.
000630	MRING_I = -I$(BENCH)/build/gen/micoring -I$(L)/micoring/include
000640	MRING_GEN = $(BENCH)/build/gen/micoring/mring_config.h
000650	$(MRING_GEN):
000660		@echo "$@ is missing: run fetch-libs.sh first (it generates micoring's SPSC configuration)" >&2; exit 1
000670	build/w2_micoring.o: $(W2)/adapter_micoring.c $(MRING_GEN) | build
000680		$(CC_LIB) $(CFLAGS) $(MRING_I) -c $< -o $@
000690	build/micoring_mring.o: $(L)/micoring/src/mring.c $(MRING_GEN) | build
000700		$(CC_LIB) $(CFLAGS) $(MRING_I) -c $< -o $@
001470	SC_OBJS += build/sc_micoring.o
001530	build/sc_micoring.o: $(SC)/adapter_micoring_sc.c | build
001540		$(CC_LIB) $(CFLAGS) -I$(L)/micoring/include -I$(L)/micoring/src -c $< -o $@
