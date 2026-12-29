000360-mbed-ticker-01	| Mbed CE ticker queue (`mbed_ticker_api.c`) | Apache-2.0 | `016ad04` (no release tag) | in the timer interrupt (`ticker_irq_handler`) | 32 bits (the hardware count; 16 and 24 bits on the host too) |
002900-mbed-ticker-01	| Mbed CE ticker queue | every alarm by the end of the first service at or after its due time | in order | the same with a count of 16 and of 24 bits |
002940-mbed-ticker-01	Mbed CE's ticker queue in S1 and S2, both within its documentation: pass, with a count of 16, 24 and
002940-mbed-ticker-02	32 bits.
