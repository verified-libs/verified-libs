000590-mbed-ticker-01	extern const timer_adapter adapter_mbed_ticker, adapter_mbed_ticker_16, adapter_mbed_ticker_24;
000700-mbed-ticker-01	    { &adapter_mbed_ticker, WITHIN },
000700-mbed-ticker-02	    { &adapter_mbed_ticker_16, WITHIN },   /* the host tests only: the same code on narrower counts */
000700-mbed-ticker-03	    { &adapter_mbed_ticker_24, WITHIN },
