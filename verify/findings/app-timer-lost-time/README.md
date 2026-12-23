# Finding: app_timer, running timers got later and the lateness added up (addressed in v1.0.0)

| | |
|---|---|
| Library | [app_timer](https://github.com/eriknyquist/app_timer), MIT (Apache-2.0 up to v0.9.0) |
| Affected | `9c98573` (v0.9.0, 2022-07-12) |
| Addressed in | [`56f1c98`](https://github.com/eriknyquist/app_timer/commit/56f1c986d89f596b02b73d79a097d04d1386da73) (v1.0.0, 2026-12-17): the default's loss is documented, and a new build option, `APP_TIMER_CONTINUOUS_COUNTER`, loses no time |
| What | each time the counter was given a new period, the running timers got later, and it added up while any timer ran; not documented |
| Found by | the timers kind's tests (timers firing later than due in long sequences), then reading the code |

## Timeline

- 2026-12-16: found at `9c98573` in the timers kind's tests; our reading of the code.
- 2026-12-17: sent to the author by email, before it went on the page.
- 2026-12-17: the author confirmed the effect, corrected our reading, and published v1.0.0.
- 2026-12-20: measured at v1.0.0 in four configurations, on the host and on six boards (below).

## What happened in v0.9.0

- Where app_timer gives the counter a new period (at an expiry; at an `app_timer_start` that makes the new timer
  the next to expire; at an `app_timer_stop` that stops the next timer to expire), the time from its reading of
  the counter to the counter's restart is not counted (`app_timer.c:339-360, 472-478, 534-538` at `9c98573`).
  Other starts and stops do not touch the counter.
- At an expiry v0.9.0 adds the period that was set instead of reading the counter (`app_timer.c:287`), so the time
  from the target count to the expiry's handling (interrupt latency) is not counted either.
- Time spent in timer handlers is counted (`app_timer.c:293, 339`); only the reprogramming around them loses time.
- The lost time makes all running timers later together, adds up while at least one timer runs, and starts again
  from 0 when none runs (`app_timer.c:346`).
- The author's corrections of our first reading (which said the counter was stopped and the stopped time was lost):
  the time is lost from the read, not from the stop; the interrupt latency at an expiry is lost too; handler time
  is counted; most starts and stops lose nothing.

## In v1.0.0

- README.rst "Features / limitations" (lines 49-56) documents the default's loss: "the time between `app_timer`
  reading the counter and the counter restarting can't be measured, and is lost".
- `APP_TIMER_CONTINUOUS_COUNTER` (README.rst "Continuous counter", lines 133-165): with a counter that keeps
  counting, and keeps its value, while a new period is set, "`app_timer` will keep track of time without losing
  any counts, so timers don't get later over time". The hardware model must meet three requirements (lines
  151-156).
- `APP_TIMER_FREERUNNING_COUNTER` (lines 109-131): with a counter that keeps counting past the target count, the
  interrupt latency at an expiry is counted; the time from the read to the restart is still lost.
- A separate fix in v1.0.0, a repeating timer re-inserted behind a timer that expires before it, is not tested:
  our tests use single-shot timers only.

## What we test since

Four configurations of v1.0.0, one per documented counter option: the default, `APP_TIMER_CONTINUOUS_COUNTER`,
`APP_TIMER_FREERUNNING_COUNTER` and `APP_TIMER_RECONFIG_WITHOUT_STOPPING`, each with a hardware model written to
the README's words for it ([`adapter_app_timer.h`](../../../kinds/timers/adapter_app_timer.h)). In our models a
compare match that comes while the interrupt is off stays pending and is delivered when the interrupt is on
again, as the author described.
On the six boards, in every configuration, no timer fired early and there was no fault in any concurrency trial
(499,617 to 1,268,760 trials per board and configuration) or cost run; the boards do not measure lateness. In the
host test (768 sequences of 20,000 steps), with `APP_TIMER_CONTINUOUS_COUNTER` no timer fired late; with the
default and with `APP_TIMER_RECONFIG_WITHOUT_STOPPING` timers fired up to 12,283 ticks late, with
`APP_TIMER_FREERUNNING_COUNTER` up to 15,045.
