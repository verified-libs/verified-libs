000610	extern const pool_adapter adapter_cmsis_rtx;
000620	static const target TARGETS[] = {
000630	#if RTX_EXCL_BROKEN
000640	    { &adapter_cmsis_rtx, CONTROL, "broken: CMSIS-RTX LDREX/STREX, STREX result ignored" },
000650	#else
000660	    { &adapter_cmsis_rtx, WITHIN, "CMSIS-RTX osRtxMemoryPool, LDREX/STREX (C)" },
000670	#endif
000680	};
000850-cmsis-rtx-mempool-01	extern const pool_adapter adapter_cmsis_rtx;
000970	    { &adapter_cmsis_rtx, WITHIN, "CMSIS-RTX osRtxMemoryPool, interrupts off (C)" },
