000720-embedded-coro-01	        ("adapter_coro_htimer", [("adapter_coro_htimer", "adapter_coro_htimer.c", [f"-I{L}/embedded-coro/inc"]),
000720-embedded-coro-02	                                 ("lib_co_htimer", f"{L}/embedded-coro/src/co_htimer.c", [f"-I{L}/embedded-coro/inc"])], False),
000720-embedded-coro-03	        ("adapter_coro_timer", [("adapter_coro_timer", "adapter_coro_timer.c", [f"-I{L}/embedded-coro/inc"])] + [(f"lib_{s}", f"{L}/embedded-coro/src/{s}.c", [f"-I{L}/embedded-coro/inc"])
000720-embedded-coro-04	                                 for s in ("co_timer", "coro", "co_sync")], False),
