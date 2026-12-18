000690-memx-01	$(1)/adapter_memx.o: adapter_memx.c adapter_memx.h pool.h | $(1)
000690-memx-02		gcc -std=c11 -O2 -g $(WARN) $(2) -I. -I$(LIBS)/memx/include -I$(LIBS)/memx/src -c $$< -o $$@
000690-memx-03	$(1)/adapter_memx_lock.o: adapter_memx_lock.c adapter_memx.h pool.h | $(1)
000690-memx-04		gcc -std=c11 -O2 -g $(WARN) $(2) -I. -I$(LIBS)/memx/include -I$(LIBS)/memx/src -c $$< -o $$@
001130-memx-01	HOST_OBJS += adapter_memx.o adapter_memx_lock.o
