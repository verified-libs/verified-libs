000320	| CMSIS-RTX `osRtxMemoryPool` (C) | CMSIS-RTX | v5.9.1, `b566de4` (with CMSIS 6 `af1b110`, Cortex_DFP `cd38dbb`) | Apache-2.0 | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M |
001020	| CMSIS-RTX | `osMemoryPoolAlloc` "may be called from Interrupt Service Routines if the parameter timeout is set to 0"; `osMemoryPoolFree` from an ISR (CMSIS-RTOS2 documentation, Memory Pool) |
001200	- *CMSIS-RTX.* Its three pool functions are called directly. On the host
001210	  they are cut out unchanged by `extract.py`, as the Armv6-M variant (pool
001220	  prechecks).
001680	CMSIS-RTX osRtxMemoryPool (C)                pass   (expected pass)  interrupt-off sections: 1290050
001840	- *CMSIS-RTX.*
001850	  - Ran on the host: its Armv6-M variant (interrupts off), the one the
001860	    two Cortex-M0+ boards run.
001870	  - Not run: its LDREX/STREX variant, which the Cortex-M4, M7 and M33
001880	    boards run. It is Arm inline assembly, and no host check runs it; the
001890	    exclusive-monitor model of the prechecks is for the later concurrency
001900	    series.
001910	  - So on those four boards the bench image's per-call checks are the only
001920	    test of the code they run.
002580	| CMSIS-RTX | 250 / 264 / 264 / 264 | 254 / 286 / 288 / 286 | 24 |
