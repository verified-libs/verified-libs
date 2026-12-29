000360-wheel-machines-01	| wheel-machines (Rust) | MIT | 0.8.0, `4ead3f3` | in the main loop (`drain`) | 64 bits: no wrap tested |
002900-wheel-machines-01	| wheel-machines | judged, pass | judged, pass | stop's answer: judged, pass |
002940-wheel-machines-01	wheel-machines in S2 (the interrupt starts or stops an alarm), outside its documentation (its calls take
002940-wheel-machines-02	the wheel by `&mut self`: in Rust an interrupt may share it only behind a lock, and our test has none): in
002940-wheel-machines-03	670 of 12,258 trials an alarm never fired, a call did not return or the library panicked.
002940-wheel-machines-04	The empty wheel for 128 alarms (8,080 bytes) stands in flash as well as in RAM, because building it at run
002940-wheel-machines-05	time needs more stack than the smallest board has.
