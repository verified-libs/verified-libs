000100	MT   := $(LIBS)/multitimer
000550	$(B)/$(1)/adapter_multitimer.o: adapter_multitimer.c timer.h | $(B)/$(1)
000560		$$(CC) $$(CFLAGS) $(2) -I$(MT) -c $$< -o $$@
000822	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_multitimer.o)
