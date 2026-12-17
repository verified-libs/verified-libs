000690-pool-allocator-01	$(1)/adapter_aajll.o: adapter_aajll.c adapter_aajll.h pool.h | $(1)
000690-pool-allocator-02		gcc -std=c11 -O2 -g $(WARN) $(2) -I. -I$(LIBS) -c $$< -o $$@
000690-pool-allocator-03	$(1)/adapter_aajll_hash.o: adapter_aajll_hash.c adapter_aajll.h pool.h | $(1)
000690-pool-allocator-04		gcc -std=c11 -O2 -g $(WARN) $(2) -I. -I$(LIBS) -c $$< -o $$@
000690-pool-allocator-05	$(1)/adapter_aajll_vol.o: adapter_aajll_vol.c adapter_aajll.h pool.h | $(1)
000690-pool-allocator-06		gcc -std=c11 -O2 -g $(WARN) $(2) -I. -I$(LIBS) -c $$< -o $$@
000690-pool-allocator-07	$(1)/adapter_aajll_hash_vol.o: adapter_aajll_hash_vol.c adapter_aajll.h pool.h | $(1)
000690-pool-allocator-08		gcc -std=c11 -O2 -g $(WARN) $(2) -I. -I$(LIBS) -c $$< -o $$@
000690-pool-allocator-09	$(1)/adapter_aajll_lock.o: adapter_aajll_lock.c adapter_aajll.h pool.h | $(1)
000690-pool-allocator-10		gcc -std=c11 -O2 -g $(WARN) $(2) -I. -I$(LIBS) -c $$< -o $$@
001130-pool-allocator-01	HOST_OBJS += adapter_aajll.o adapter_aajll_hash.o adapter_aajll_vol.o adapter_aajll_hash_vol.o adapter_aajll_lock.o
