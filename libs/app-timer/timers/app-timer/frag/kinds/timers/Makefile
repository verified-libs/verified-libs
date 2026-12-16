000100-app-timer-01	AT   := $(LIBS)/app_timer
000560-app-timer-01	$(B)/$(1)/adapter_app_timer.o: adapter_app_timer.c timer.h | $(B)/$(1)
000560-app-timer-02		$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
000840-app-timer-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer.o)
