000310	| ThreadX block pool (C) | Eclipse ThreadX | v6.5.2.202603_rel, `93387b0` | MIT | interrupts off (`TX_DISABLE`), the release's port for each core |
001010	| ThreadX | `tx_block_allocate` and `tx_block_release` "Allowed From: Initialization, threads, timers, and ISRs"; allocate from a non-thread only with `TX_NO_WAIT` (ThreadX documentation, chapter 4; its repository `eclipse-threadx/rtos-docs` is archived) |
001170	- *ThreadX.* It runs without its scheduler, through
001180	  `tx_kernel_stubs.c`. The stubs are never reached with `TX_NO_WAIT`, and
001190	  stop the program if they are.
001670	ThreadX block pool (C)                       pass   (expected pass)  interrupt-off sections: 1290243
002570	| ThreadX | 974 / 678 / 678 / 678 | 1050 / 714 / 710 / 722 | 192 (a pointer in front of every block) |
