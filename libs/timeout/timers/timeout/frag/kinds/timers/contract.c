000530-timeout-01	extern const timer_adapter adapter_timeout;
000600-timeout-01	    /* its expiry runs in timeouts_get, in the main loop; nothing about interrupts (timeout.h) */
000600-timeout-02	    { &adapter_timeout, NA, OUTSIDE },
