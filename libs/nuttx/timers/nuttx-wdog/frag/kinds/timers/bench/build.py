000810	        # NuttX: its own headers first (on ARM the compiler's stdint.h does not pass on to NuttX's), the sim
000820	        # architecture's headers as on the host (build/nuttx_inc/arch)
000830	        ("adapter_nuttx", [("adapter_nuttx", "adapter_nuttx.c",
000840	                            ["-w", "-nostdinc", "-Ishims/nuttx", "-Ibuild/nuttx_inc", "-isystem", f"{L}/nuttx/include",
000850	                             "-isystem", gcc_inc, f"-I{L}/nuttx/sched"])], False),
