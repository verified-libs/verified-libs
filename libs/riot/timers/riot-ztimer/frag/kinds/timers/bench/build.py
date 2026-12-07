000560	INC_RIOT = ["-Ishims/riot", f"-I{L}/riot/sys/include", f"-I{L}/riot/core/include", f"-I{L}/riot/core/lib/include"]
000770	        ("adapter_riot_ztimer", [("adapter_riot_ztimer", "adapter_riot_ztimer.c", INC_RIOT),
000780	                                 ("lib_ztimer_core", f"{L}/riot/sys/ztimer/core.c", ["-w"] + INC_RIOT)], False),
