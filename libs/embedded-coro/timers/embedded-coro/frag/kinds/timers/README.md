000360-embedded-coro-01	| embedded-coro, hard timers (`co_htimer`) | MIT | the head, `d2d7b3b` | in the periodic timer interrupt (`co_htimer_tick_isr`) | 32 bits (ticks) |
000360-embedded-coro-02	| embedded-coro, soft timers (`co_timer`) | MIT | the head, `d2d7b3b` | in the main loop (`co_sched_run`) | 32 bits (ms) |
002900-embedded-coro-01	| embedded-coro, hard timers | every alarm by the end of the first service at or after its due time | in order | |
002900-embedded-coro-02	| embedded-coro, soft timers | every alarm by the end of the first service at or after its due time | out of order: 584,732 fires (it documents an order by priority) | |
002940-embedded-coro-01	embedded-coro's hard timers in S1, within its documentation: pass; in S2 (the interrupt starts or stops
002940-embedded-coro-02	an alarm), outside its documentation: nothing observed. Its soft timers in S2, outside its
002940-embedded-coro-03	documentation: in 216 of 37,692 trials an alarm never fired.
