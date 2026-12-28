000513	extern const timer_adapter adapter_embassy;
000760	    /* the queue behind a critical section in the driver's schedule_wake and alarm, as embassy-time-driver documents;
000770	     * nothing about calling schedule_wake from an interrupt */
000780	    { &adapter_embassy, WITHIN, OUTSIDE },
