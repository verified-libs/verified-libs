000110	LWIP := $(LIBS)/lwip/src
000120	INC_LWIP := -Ishims/lwip -I$(LWIP)/include
000570	$(B)/$(1)/adapter_lwip.o: adapter_lwip.c timer.h | $(B)/$(1)
000580		$$(CC) $$(CFLAGS) $(2) $(INC_LWIP) -I$(LWIP) -c $$< -o $$@
000590	$(B)/$(1)/sys_arch.o: shims/lwip/sys_arch.c timer.h | $(B)/$(1)
000600		$$(CC) $$(CFLAGS) $(2) $(INC_LWIP) -c $$< -o $$@
000610	$(B)/$(1)/lib_memp.o: | $(B)/$(1)
000620		$$(CC) -O2 -g -w $(2) $(INC_LWIP) -c $(LWIP)/core/memp.c -o $$@
000824	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_lwip.o sys_arch.o lib_memp.o)
