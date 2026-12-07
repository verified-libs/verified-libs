000800	    "pb_nanopb": ["nanopb"],
001130	    nanopb = [f"-I{G}/nanopb", f"-I{L}/nanopb"]
001170	        "pb_nanopb": ([("c", f"{KIND}/adapter_nanopb.c", "adapter_nanopb", nanopb),
001180	                       ("c", f"{G}/nanopb/vl.pb.c", "gen_nanopb_vl", nanopb),
001190	                       ("c", f"{G}/nanopb/vl_table.pb.c", "gen_nanopb_vl_table", nanopb),
001200	                       ("c", f"{G}/nanopb/vl2.pb.c", "gen_nanopb_vl2", nanopb),
001210	                       ("c", f"{L}/nanopb/pb_common.c", "lib_nanopb_common", nanopb),
001220	                       ("c", f"{L}/nanopb/pb_decode.c", "lib_nanopb_decode", nanopb),
001230	                       ("c", f"{L}/nanopb/pb_encode.c", "lib_nanopb_encode", nanopb)], None),
