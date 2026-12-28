000227	INC_LIB="$INC_LIB -Ishims -I$LIBS/cmsis-rtx/Include -I$LIBS/cmsis-rtx/Source -I$LIBS/cmsis-rtx/Config -I$LIBS/cmsis6/CMSIS/Core/Include -I$LIBS/cmsis6/CMSIS/RTOS2/Include -DOS_EVR_MEMORY=0"
000240-cmsis-rtx-mempool-01	C_CONFIGS="$C_CONFIGS cmsis_rtx"
000240-cmsis-rtx-mempool-02	OWN_C="$OWN_C adapter_cmsis_rtx.c"
000240-cmsis-rtx-mempool-03	LIB_C="$LIB_C $LIBS/cmsis-rtx/Source/rtx_mempool.c"
000830	                cmsis_rtx)   own="$o/adapter_cmsis_rtx.c.o $o/${L}_cmsis-rtx_Source_rtx_mempool.c.o" ;;
