000780	$(B)/$(1)/adapter_rtic.o: adapter_rtic.c timer.h | $(B)/$(1)
000790		$$(CC) $$(CFLAGS) $(2) -c $$< -o $$@
000840-rtic-time-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_rtic.o)
