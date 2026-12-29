000090-embedded-coro-01	CORO := $(LIBS)/embedded-coro
000540-embedded-coro-01	$(B)/$(1)/adapter_coro_htimer.o: adapter_coro_htimer.c timer.h | $(B)/$(1)
000540-embedded-coro-02		$$(CC) $$(CFLAGS) $(2) -I$(CORO)/inc -c $$< -o $$@
000540-embedded-coro-03	$(B)/$(1)/adapter_coro_timer.o: adapter_coro_timer.c timer.h | $(B)/$(1)
000540-embedded-coro-04		$$(CC) $$(CFLAGS) $(2) -I$(CORO)/inc -c $$< -o $$@
000540-embedded-coro-05	$(B)/$(1)/lib_co_htimer.o: | $(B)/$(1)
000540-embedded-coro-06		$$(CC) -O2 -g -w $(2) -I$(CORO)/inc -c $(CORO)/src/co_htimer.c -o $$@
000540-embedded-coro-07	$(B)/$(1)/lib_co_timer.o: | $(B)/$(1)
000540-embedded-coro-08		$$(CC) -O2 -g -w $(2) -I$(CORO)/inc -c $(CORO)/src/co_timer.c -o $$@
000540-embedded-coro-09	$(B)/$(1)/lib_coro.o: | $(B)/$(1)
000540-embedded-coro-10		$$(CC) -O2 -g -w $(2) -I$(CORO)/inc -c $(CORO)/src/coro.c -o $$@
000540-embedded-coro-11	$(B)/$(1)/lib_co_sync.o: | $(B)/$(1)
000540-embedded-coro-12		$$(CC) -O2 -g -w $(2) -I$(CORO)/inc -c $(CORO)/src/co_sync.c -o $$@
000820-embedded-coro-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_coro_htimer.o adapter_coro_timer.o lib_co_htimer.o lib_co_timer.o lib_coro.o lib_co_sync.o)
