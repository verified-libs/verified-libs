000980	    "adapter_crcany.c",
001140	    f"{GEN}/crc32iso_hdlc.c",
001150	    f"{GEN}/crc16ibm_3740.c",
001160	    f"{GEN}/crc8smbus.c",
002760	        f"-I{GEN}",
005040	    if not os.path.exists(os.path.join(KIND, "build/gen/ok")):
005050	        sys.exit("the generated crcany code is missing: make build/gen/ok first")
