000820	    "pb_roo_pb": ["roo/out"],
001140	    roo = [f"-I{G}/roo/out"] + [f"-I{L}/{d}/src" for d in ("roo_pb", "roo_io", "roo_logging", "roo_backport",
001150	                                                           "roo_time", "roo_threads", "roo_flags")]
001260	        "pb_roo_pb": ([("c++17", f"{KIND}/adapter_roo_pb.cpp", "adapter_roo_pb", roo),
001270	                       ("c++17", f"{L}/roo_pb/src/roo_pb/wire.cpp", "lib_roo_wire", roo),
001280	                       ("c++17", f"{L}/roo_io/src/roo_io/text/unicode.cpp", "lib_roo_unicode", roo)], None),
