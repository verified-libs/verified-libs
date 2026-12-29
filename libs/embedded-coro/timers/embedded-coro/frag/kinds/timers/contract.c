000510-embedded-coro-01	extern const timer_adapter adapter_coro_htimer, adapter_coro_timer;
000590-embedded-coro-01	    /* hard timers: co_htimer_tick_isr in the interrupt, the main loop's calls under the injected lock (co_htimer.h:9 at d2d7b3b);
000590-embedded-coro-02	     * from an interrupt only a callback's restart is documented (:109), so a start or stop there is outside */
000590-embedded-coro-03	    { &adapter_coro_htimer, WITHIN, OUTSIDE },
000590-embedded-coro-04	    /* soft timers: co_sched_run in the main loop; nothing about interrupts (co_timer.h) */
000590-embedded-coro-05	    { &adapter_coro_timer, NA, OUTSIDE },
