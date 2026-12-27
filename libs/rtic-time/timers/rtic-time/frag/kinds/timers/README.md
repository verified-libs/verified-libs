000410	| rtic-time timer queue (Rust) | MIT OR Apache-2.0 | 3.1.0, `fdb6fdb` | in the timer interrupt (`on_monotonic_interrupt`) | 32 bits (`u32` ticks) |
002540	**rtic-time** (`rust/src/rtic.rs`). Its `TimerQueue` with a backend of ours on
002550	the test's time, 32-bit ticks (the queue compares with wrapping, so the wrap
002560	is tested):
002570	- the queue's critical sections (critical-section 1, `set_impl!`) are the
002580	  test's interrupts off, as a single-core implementation does;
002590	- a timer is the future of `TimerQueue::delay`, polled once with a waker of
002600	  its own; the expiry is the wake, done by `on_monotonic_interrupt` in the
002610	  timer interrupt;
002620	- a stop drops the future, which takes it out of the queue;
002630	- `delay` adds one tick ("by definition timers have an uncertainty of one
002640	  period"), so it is never early, and observed up to one tick later.
002650	
002910	| rtic-time | 455,638 alarms fired later, in a service that began at most 1 tick after the due time (its `delay` adds one tick) | in order | |
