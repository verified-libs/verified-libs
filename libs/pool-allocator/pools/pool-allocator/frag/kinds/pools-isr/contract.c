000850-pool-allocator-01	extern const pool_adapter adapter_aajll, adapter_aajll_lock;
001010-pool-allocator-01	    /* pool-allocator: one writer only, two writers "Undefined; the caller must serialise them" (docs/design.md:82);
001010-pool-allocator-02	     * the second with interrupts off around acquire and release, the exclusion it asks for (docs/design.md:51) */
001010-pool-allocator-03	    { &adapter_aajll, OUTSIDE, 0 },
001010-pool-allocator-04	    { &adapter_aajll_lock, WITHIN, 0 },
