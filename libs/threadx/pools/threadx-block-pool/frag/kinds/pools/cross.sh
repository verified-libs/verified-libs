000222	INC_LIB="$INC_LIB -I$LIBS/threadx/common/inc"
000240-threadx-block-pool-01	C_CONFIGS="$C_CONFIGS threadx"
000240-threadx-block-pool-02	OWN_C="$OWN_C adapter_threadx.c tx_kernel_stubs.c"
000240-threadx-block-pool-03	LIB_C="$LIB_C $LIBS/threadx/common/src/tx_block_allocate.c $LIBS/threadx/common/src/tx_block_release.c"
000240-threadx-block-pool-04	LIB_C="$LIB_C $LIBS/threadx/common/src/tx_block_pool_create.c $LIBS/threadx/common/src/tx_block_pool_delete.c"
000820	                threadx)     own="$o/adapter_threadx.c.o $o/tx_kernel_stubs.c.o $(ls $o/${L}_threadx_common_src_tx_block_*.o)" ;;
