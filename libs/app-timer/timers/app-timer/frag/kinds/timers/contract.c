000530-app-timer-01	extern const timer_adapter adapter_app_timer;
000600-app-timer-01	    /* app_timer_target_count_reached "inside the interrupt handler"; start and stop "in higher-priority interrupt
000600-app-timer-02	     * contexts" behind set_interrupts_enabled (app_timer_api.h) */
000600-app-timer-03	    { &adapter_app_timer, WITHIN, WITHIN },
