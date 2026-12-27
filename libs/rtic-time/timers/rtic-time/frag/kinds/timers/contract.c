000530-rtic-time-01	extern const timer_adapter adapter_rtic;
000790	    /* on_monotonic_interrupt "in the interrupt handler of the hardware timer", the queue in global critical sections;
000800	     * nothing about awaiting or dropping a delay in an interrupt */
000810	    { &adapter_rtic, WITHIN, OUTSIDE },
