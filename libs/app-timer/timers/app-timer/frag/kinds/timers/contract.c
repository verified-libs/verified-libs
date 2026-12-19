000530-app-timer-01	extern const timer_adapter adapter_app_timer;
000530-app-timer-02	extern const timer_adapter adapter_app_timer_cc;
000530-app-timer-03	extern const timer_adapter adapter_app_timer_fr;
000530-app-timer-04	extern const timer_adapter adapter_app_timer_rw;
000600-app-timer-01	    /* app_timer_target_count_reached "inside the interrupt handler"; start and stop "in higher-priority interrupt
000600-app-timer-02	     * contexts" behind set_interrupts_enabled (app_timer_api.h) */
000600-app-timer-03	    { &adapter_app_timer, WITHIN, WITHIN },
000600-app-timer-04	    { &adapter_app_timer_cc, WITHIN, WITHIN },
000600-app-timer-05	    { &adapter_app_timer_fr, WITHIN, WITHIN },
000600-app-timer-06	    { &adapter_app_timer_rw, WITHIN, WITHIN },
