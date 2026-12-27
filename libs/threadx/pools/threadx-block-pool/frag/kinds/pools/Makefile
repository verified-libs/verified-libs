000140	TX    := $(LIBS)/threadx
000220	TX_SRC   := $(addprefix $(TX)/common/src/,tx_block_allocate.c tx_block_release.c tx_block_pool_create.c tx_block_pool_delete.c)
000300	INC_TX   := -I$(TX)/common/inc
000620	$(1)/adapter_threadx.o: adapter_threadx.c pool.h | $(1)
000630		gcc -O2 -g $(WARN) $(2) -I. $(INC_TX) -Iports/host -c $$< -o $$@
000640	$(1)/tx_kernel_stubs.o: tx_kernel_stubs.c | $(1)
000650		gcc -O2 -g $(WARN) $(2) -I. $(INC_TX) -Iports/host -c $$< -o $$@
000880	$(1)/lib_tx_%.o: | $(1)
000890		gcc -O2 -g $(2) -w -I. $(INC_TX) -Iports/host -c $(TX)/common/src/tx_$$*.c -o $$@
001120-threadx-block-pool-01	HOST_OBJS += adapter_threadx.o tx_kernel_stubs.o $(addprefix lib_tx_,$(notdir $(patsubst $(TX)/common/src/tx_%,%,$(TX_SRC:.c=.o))))
