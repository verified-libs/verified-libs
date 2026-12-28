000406	RUST_POOLS += heapless
000780	$(1)/adapter_rust_heapless.o: rust/heapless/adapter_heapless.c rust/rust_adapter.h pool.h | $(1)
000790		gcc -O2 -g $(WARN) $(2) -I. -c $$< -o $$@
001120-heapless-pool-01	HOST_OBJS += adapter_rust_heapless.o
001290-tools-01-heapless-pool-01	MIRI += heapless
