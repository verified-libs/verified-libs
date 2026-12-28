000240	LWIP  := $(LIBS)/lwip/src
000330	INC_LWIP := -I$(K)/shims/lwip -I$(LWIP)/include
000463	OBJS += $(addprefix $(B)/,adapter_lwip.o sys_arch.o lib_memp.o)
001250	$(B)/adapter_lwip.o: $(K)/adapter_lwip.c | $(B)
001260		$(CC) $(INC_LWIP) -c $< -o $@
001270	$(B)/sys_arch.o: $(K)/shims/lwip/sys_arch.c | $(B)
001280		$(CC) $(INC_LWIP) -c $< -o $@
001290	$(B)/lib_memp.o: | $(B)
001300		$(LIBCC) $(INC_LWIP) -c $(LWIP)/core/memp.c -o $@
