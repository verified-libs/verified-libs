000100-timeout-01	TOC  := $(LIBS)/timeout
000560-timeout-01	$(B)/$(1)/adapter_timeout.o: adapter_timeout.c timer.h | $(B)/$(1)
000560-timeout-02		$$(CC) $$(CFLAGS) $(2) -I$(TOC) -c $$< -o $$@
000840-timeout-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_timeout.o)
