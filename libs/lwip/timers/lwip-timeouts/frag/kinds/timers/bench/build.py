000570	INC_LWIP = ["-Ishims/lwip", f"-I{L}/lwip/src/include"]
000740	        ("adapter_lwip", [("adapter_lwip", "adapter_lwip.c", INC_LWIP + [f"-I{L}/lwip/src"]),
000750	                          ("lwip_port", "shims/lwip/sys_arch.c", INC_LWIP),
000760	                          ("lib_memp", f"{L}/lwip/src/core/memp.c", ["-w"] + INC_LWIP)], False),
