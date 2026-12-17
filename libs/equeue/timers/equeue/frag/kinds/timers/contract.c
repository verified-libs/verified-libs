000530-equeue-01	extern const timer_adapter adapter_equeue;
000600-equeue-01	    /* its expiry runs in equeue_dispatch, in the main loop; equeue_call_in and equeue_cancel "irq safe" (equeue.h at 3a8a8b1) */
000600-equeue-02	    { &adapter_equeue, NA, WITHIN },
