000100-app-timer-01	AT   := $(LIBS)/app_timer
000560-app-timer-01	$(B)/$(1)/adapter_app_timer.o: adapter_app_timer.c adapter_app_timer.h timer.h | $(B)/$(1)
000560-app-timer-02		$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
000560-app-timer-03	$(B)/$(1)/adapter_app_timer_cc.o: adapter_app_timer_cc.c adapter_app_timer.h timer.h | $(B)/$(1)
000560-app-timer-04		$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
000560-app-timer-05	$(B)/$(1)/adapter_app_timer_fr.o: adapter_app_timer_fr.c adapter_app_timer.h timer.h | $(B)/$(1)
000560-app-timer-06		$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
000560-app-timer-07	$(B)/$(1)/adapter_app_timer_rw.o: adapter_app_timer_rw.c adapter_app_timer.h timer.h | $(B)/$(1)
000560-app-timer-08		$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
000840-app-timer-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer.o)
000840-app-timer-02	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_cc.o)
000840-app-timer-03	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_fr.o)
000840-app-timer-04	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_rw.o)
