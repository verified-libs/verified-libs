000720-mbed-ticker-01	        ("adapter_mbed_ticker", [(n, s, ["-Ishims/mbed", f"-I{L}/mbed-ticker/hal/include", f"-I{L}/mbed-ticker/platform/include",
000720-mbed-ticker-02	                                      "-DMBED_CONF_TARGET_CUSTOM_TICKERS=1", "-DNDEBUG"]) for n, s in (
000720-mbed-ticker-03	            ("adapter_mbed_ticker", "adapter_mbed_ticker.c"),
000720-mbed-ticker-04	            ("lib_mbed_ticker_api", f"{L}/mbed-ticker/hal/source/mbed_ticker_api.c"),
000720-mbed-ticker-05	            ("lib_mbed_critical", f"{L}/mbed-ticker/platform/source/mbed_critical.c"))], False),
