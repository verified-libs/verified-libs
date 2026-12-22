000170	WAVE2_OBJS += build/w2_micoring.o build/micoring_mring.o $(MICORING_ZC)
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
000700-micoring-01	# its zero-copy interface (v1.0.1), an object of its own; the stress test links it with library 9
000700-micoring-02	MICORING_ZC = build/micoring_zc.o
000700-micoring-03	build/micoring_zc.o: $(L)/micoring/src/mring_zc.c $(MRING_GEN) | build
000700-micoring-04		$(CC_LIB) $(CFLAGS) $(MRING_I) -c $< -o $@
000700-micoring-05	# its three further SPSC modes: per mode the adapter, mring.c and mring_zc.c, with the mode's generated config first
000700-micoring-06	# and the library's functions renamed (adapters_own/micoring_names.h)
000700-micoring-07	MI_F_padded = -DMI_PFX=mip_ -DMI_ADAPTER=adapter_micoring_padded -DMI_WANT=MRING_CONCURRENCY_SPSC_PADDED
000700-micoring-08	MI_F_shadow = -DMI_PFX=mih_ -DMI_ADAPTER=adapter_micoring_shadow -DMI_WANT=MRING_CONCURRENCY_SPSC_SHADOW
000700-micoring-09	MI_F_both = -DMI_PFX=mib_ -DMI_ADAPTER=adapter_micoring_both -DMI_WANT=MRING_CONCURRENCY_SPSC_PADDED_SHADOW
000700-micoring-10	# the benchmark's own build alone (BENCH is . there): the shadow modes' block calls call again for the rest (the adapter's head)
000700-micoring-11	MI_REST_shadow = $(if $(filter .,$(BENCH)),-DMI_REST)
000700-micoring-12	MI_REST_both = $(MI_REST_shadow)
000700-micoring-13	MI_CC = $(CC_LIB) $(CFLAGS) $(MI_F_$*) -include $(BENCH)/adapters_own/micoring_names.h -I$(BENCH)/build/gen/micoring/$* -I$(L)/micoring/include
000700-micoring-14	$(patsubst %,build/own_micoring_%.o,padded shadow both): build/own_micoring_%.o: $(BENCH)/adapters_own/adapter_micoring_modes.c $(MRING_GEN) | build
000700-micoring-15		$(MI_CC) $(MI_REST_$*) -c $< -o $@
000700-micoring-16	$(patsubst %,build/micoring_%_mring.o,padded shadow both): build/micoring_%_mring.o: $(L)/micoring/src/mring.c $(MRING_GEN) | build
000700-micoring-17		$(MI_CC) -c $< -o $@
000700-micoring-18	$(patsubst %,build/micoring_%_zc.o,padded shadow both): build/micoring_%_zc.o: $(L)/micoring/src/mring_zc.c $(MRING_GEN) | build
000700-micoring-19		$(MI_CC) -c $< -o $@
001470	SC_OBJS += build/sc_micoring.o
001530	build/sc_micoring.o: $(SC)/adapter_micoring_sc.c | build
001540		$(CC_LIB) $(CFLAGS) -I$(L)/micoring/include -I$(L)/micoring/src -c $< -o $@
