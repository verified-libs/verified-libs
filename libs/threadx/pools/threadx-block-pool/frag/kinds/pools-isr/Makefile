000190	TX    := $(LIBS)/threadx
000280	INC_TX   := -I$(TX)/common/inc -I$(K)/ports/host
000430	TX_OBJS := $(addprefix $(B)/lib_tx_,block_allocate.o block_release.o block_pool_create.o block_pool_delete.o)
000470-threadx-block-pool-01	OBJS += $(addprefix $(B)/,adapter_threadx.o tx_kernel_stubs.o) $(TX_OBJS)
000910	$(B)/adapter_threadx.o: $(K)/adapter_threadx.c | $(B)
000920		$(CC) $(INC_TX) -c $< -o $@
000930	$(B)/tx_kernel_stubs.o: $(K)/tx_kernel_stubs.c | $(B)
000940		$(CC) $(INC_TX) -c $< -o $@
000950	$(B)/lib_tx_%.o: | $(B)
000960		$(LIBCC) $(INC_TX) -c $(TX)/common/src/tx_$*.c -o $@
