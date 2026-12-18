001120-memx-01	$(B)/adapter_memx.o: $(K)/adapter_memx.c $(K)/adapter_memx.h | $(B)
001120-memx-02		gcc -std=c11 -O2 -g $(WARN) -I. -I$(K) -I$(LIBS)/memx/include -I$(LIBS)/memx/src -c $< -o $@
001120-memx-03	$(B)/adapter_memx_lock.o: $(K)/adapter_memx_lock.c $(K)/adapter_memx.h | $(B)
001120-memx-04		gcc -std=c11 -O2 -g $(WARN) -I. -I$(K) -I$(LIBS)/memx/include -I$(LIBS)/memx/src -c $< -o $@
000470-memx-01	OBJS += $(addprefix $(B)/,adapter_memx.o adapter_memx_lock.o)
