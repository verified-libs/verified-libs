000090-mbed-ticker-01	MB   := $(LIBS)/mbed-ticker
000090-mbed-ticker-02	INC_MB := -Ishims/mbed -I$(MB)/hal/include -I$(MB)/platform/include -DMBED_CONF_TARGET_CUSTOM_TICKERS=1
000540-mbed-ticker-01	$(B)/$(1)/adapter_mbed_ticker.o: adapter_mbed_ticker.c timer.h | $(B)/$(1)
000540-mbed-ticker-02		$$(CC) $$(CFLAGS) $(2) $(INC_MB) -DVL_NARROW -c $$< -o $$@
000540-mbed-ticker-03	$(B)/$(1)/lib_mbed_ticker_api.o: | $(B)/$(1)
000540-mbed-ticker-04		$$(CC) -O2 -g -w $(2) $(INC_MB) -c $(MB)/hal/source/mbed_ticker_api.c -o $$@
000540-mbed-ticker-05	$(B)/$(1)/lib_mbed_critical.o: | $(B)/$(1)
000540-mbed-ticker-06		$$(CC) -O2 -g -w $(2) $(INC_MB) -c $(MB)/platform/source/mbed_critical.c -o $$@
000820-mbed-ticker-01	LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_mbed_ticker.o lib_mbed_ticker_api.o lib_mbed_critical.o)
