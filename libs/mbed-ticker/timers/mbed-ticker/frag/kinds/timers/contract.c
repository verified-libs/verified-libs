000510-mbed-ticker-01	extern const timer_adapter adapter_mbed_ticker, adapter_mbed_ticker_16, adapter_mbed_ticker_24;
000590-mbed-ticker-01	    /* its handler runs in the ticker's interrupt; Timeout and TimerEvent, whose calls these are: "Synchronization level:
000590-mbed-ticker-02	     * Interrupt safe" (Timeout.h, TimerEvent.h at 016ad04); the last two on the host only: narrower counts */
000590-mbed-ticker-03	    { &adapter_mbed_ticker, WITHIN, WITHIN },
000590-mbed-ticker-04	    { &adapter_mbed_ticker_16, WITHIN, WITHIN },
000590-mbed-ticker-05	    { &adapter_mbed_ticker_24, WITHIN, WITHIN },
