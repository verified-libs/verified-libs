000530-threadx-timers-01	extern const timer_adapter adapter_threadx;
000720	    /* expiration in the timer interrupt (TX_TIMER_PROCESS_IN_ISR); activate, deactivate and change "Allowed From
000730	     * ... ISRs" (ThreadX's chapter 4) */
000740	    { &adapter_threadx, WITHIN, WITHIN },
