000850-memx-01	extern const pool_adapter adapter_memx, adapter_memx_lock;
001010-memx-01	    /* memx: "not thread-safe"; an interrupt handler and the main loop sharing it need interrupts off (README.md:71-72);
001010-memx-02	     * the second with interrupts off around alloc and free, the protection it asks for */
001010-memx-03	    { &adapter_memx, OUTSIDE, 0 },
001010-memx-04	    { &adapter_memx_lock, WITHIN, 0 },
