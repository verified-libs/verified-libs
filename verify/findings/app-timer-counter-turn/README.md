# Finding: app_timer, three ways to lose a timer or have it come late (fixed in v1.0.1)

| | |
|---|---|
| Library | [app_timer](https://github.com/eriknyquist/app_timer), MIT |
| Affected | `56f1c98` (v1.0.0, 2026-12-17) |
| Fixed in | v1.0.1 (`63f5dce`, 2026-12-28): [`39f0784`](https://github.com/eriknyquist/app_timer/commit/39f0784), [`c6f0344`](https://github.com/eriknyquist/app_timer/commit/c6f0344), [`b3221a7`](https://github.com/eriknyquist/app_timer/commit/b3221a7) |
| Found by | reading the code, then small programs with a simulated counter |

## Timeline

- 2026-12-26: found at v1.0.0 and sent to the author by email. The author confirmed all three the same day.
- 2026-12-28: v1.0.1 released.
- 2026-12-29: our programs run again on both versions (below).
- 2026-12-29 and 2026-12-30: v1.0.1 tested on the six boards: its four configurations pass both concurrency scenarios (five boards on 29 December with tools-v1.21.49, the
  Pico 2 on 30 December with tools-v1.21.51).

## What happened in v1.0.0

1. **A turn of the counter was lost.** With `APP_TIMER_FREERUNNING_COUNTER` or `APP_TIMER_CONTINUOUS_COUNTER`, a timer longer than one turn of the counter came a whole turn
   late, or never, when the expiry was handled one count late. On a simulated 16-bit counter a timer of 100,000 counts, handled one count late once, came at 165,536;
   handled one count late every time, it had not come after 2,000,000 counts. The default was not affected.
2. **A start from an interrupt that had waited was lost.** When an interrupt of higher priority came while `app_timer_target_count_reached` ran and had to wait, and then
   started the next timer to expire, the counter was not set for it. That timer never fired, or only when another running timer made the library look again.
3. **A timer started twice.** `app_timer_start` read the timer's state before it turned interrupts off. When an interrupt started the same timer in between, the timer was put
   into the list twice: another timer did not fire, or the next `app_timer_start` did not return.

## In v1.0.1

1. With these two options the counter is set for at most half a turn at a time.
2. The library notes that it has left the function before it turns interrupts on again.
3. The state is read with interrupts off.

The programs, on both versions:

| | v1.0.0 | v1.0.1 |
|---|---|---|
| 1: 100,000 counts on a 16-bit counter, always one count late, either option | not fired in 2,000,000 counts | fired one count late |
| 2: an interrupt at each of the counts 900 to 1,100 starts a timer | 50 of 201 wrong | 0 of 201 wrong |
| 3: 80 programs with random timers, the interrupt inside `app_timer_start` | 80 lose an expiry or hang | 0 |

v1.0.1 also mends points the author found. Among them: a repeating timer's periods now count from when it was due, so one late expiry no longer moves the ones after it.
