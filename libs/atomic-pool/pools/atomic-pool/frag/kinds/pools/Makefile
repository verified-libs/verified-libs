000404	RUST_POOLS += atomic-pool
000800	$(1)/adapter_rust_atomic-pool.o: rust/atomic-pool/adapter_atomic_pool.c rust/rust_adapter.h pool.h | $(1)
000810		gcc -O2 -g $(WARN) $(2) -I. -c $$< -o $$@
001105	HOST_OBJS += adapter_rust_atomic-pool.o
001291	MIRI += atomic-pool
