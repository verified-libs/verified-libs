001120-pool-allocator-01	$(B)/adapter_aajll.o: $(K)/adapter_aajll.c $(K)/adapter_aajll.h | $(B)
001120-pool-allocator-02		gcc -std=c11 -O2 -g $(WARN) -I. -I$(K) -I$(LIBS) -c $< -o $@
001120-pool-allocator-03	$(B)/adapter_aajll_lock.o: $(K)/adapter_aajll_lock.c $(K)/adapter_aajll.h | $(B)
001120-pool-allocator-04		gcc -std=c11 -O2 -g $(WARN) -I. -I$(K) -I$(LIBS) -c $< -o $@
000470-pool-allocator-01	OBJS += $(addprefix $(B)/,adapter_aajll.o adapter_aajll_lock.o)
