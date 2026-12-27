000380	| ThreadX application timers, `TX_TIMER_PROCESS_IN_ISR` | MIT | v6.5.2.202603_rel, `93387b0` (the pools kind's pin) | in the periodic timer interrupt (`_tx_timer_interrupt`) | 32 bits (ticks) |
001560	## ThreadX added (2026-11-28)
001570	
001580	**How it is built** (its adapter and host port come with ThreadX's branch). ThreadX's
001590	timer files (`common/src/tx_timer_*.c`) are built alone, compiled unchanged
001600	inside the adapter:
001610	- `TX_TIMER_PROCESS_IN_ISR`: expired timers are processed in the timer
001620	  interrupt, not in ThreadX's timer thread (there are no threads here);
001630	- `TX_DISABLE_ERROR_CHECKING`: the services without ThreadX's
001640	  error-checking layer, an option ThreadX documents;
001650	- the port header is ours, the pools kind's host port, with the test's
001660	  interrupts off;
001670	- the tick is the release's own C handler of its Linux port
001680	  (`ports/linux/gnu/src/tx_timer_interrupt.c`), with its Linux mutex and debug
001690	  log as nothing.
001700	
001710	ThreadX takes a periodic tick, so the interface has `periodic`: the test calls
001720	the interrupt once per tick and moves the count only by ticks. That is with no
001730	time passing inside a call, and with delays up to 4096 ticks (the test's
001740	limit, not ThreadX's). ThreadX takes no delay of 0, so the interface has
001750	`min_delay` (1 here).
001760	
001770	**The results.** It passes:
001780	- the scenario test, 384 sequences, plain and with ASan and UBSan;
001790	- S1 and S2, both within its documentation: `tx_timer_activate` and
001800	  `tx_timer_deactivate` are "Allowed From: Initialization, threads, timers,
001810	  and ISRs", `tx_timer_change` "Threads, timers, and ISRs" (rtos-docs,
001820	  `rtos-docs/threadx/chapter4.md`).
001830	
001840	**A correction of ours.** The first adapter turned a delay of 0 into 1 itself,
001850	so S1 judged an alarm due at the current tick as out of order. The test now
001860	gives such a library no delay below its `min_delay`.
001870	
002880	| ThreadX | every alarm fired by the end of the first service (tick) at or after its due time | across due times: in order; at the same time: judged, pass | C2: one tick early allowed; none fired early |
