000360-app-timer-01	| app_timer, its default and its three counter options | MIT | v1.0.1, `63f5dce` | in the timer interrupt (`app_timer_target_count_reached`) | 32 bits (counts) |
002900-app-timer-01	| app_timer | up to 12,283 ticks after its due time, over sequences of 20,000 steps (the time it documents as lost adds up): 594,262 alarms | out of order: 68,189 fires | |
002900-app-timer-02	| app_timer, continuous counter | every alarm by the end of the first service at or after its due time | in order | |
002900-app-timer-03	| app_timer, free-running counter | up to 33,289 ticks after its due time, over sequences of 20,000 steps (the time it documents as lost adds up): 690,846 alarms | out of order: 66,848 fires | |
002900-app-timer-04	| app_timer, reconfigured without stopping | up to 12,283 ticks after its due time, over sequences of 20,000 steps (the time it documents as lost adds up): 594,262 alarms | out of order: 68,189 fires | |
002940-app-timer-01	app_timer's four configurations in S1 and S2, both within its documentation: pass. With the free-running
002940-app-timer-02	option: in this test the interrupt comes exactly at the target count; the library then sets the counter
002940-app-timer-03	once more after most starts, which adds to the counts it loses. With an interrupt that comes a few
002940-app-timer-04	counts later it does not.
