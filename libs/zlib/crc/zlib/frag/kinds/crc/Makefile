000230	INC += -I$(LIBS)/zlib
000310	LIBSRC_zlib_crc32      := $(LIBS)/zlib/crc32.c
000420	LIBOBJ += zlib_crc32
000490	OWN_C   += adapter_zlib.c
000587	HOST_OBJ += lib_zlib_crc32_w4.o adapter_zlib_w4.o
000710	# zlib's braided code takes 8-byte words on the host (x86-64) and 4-byte words
000720	# on the boards: another loop and other tables. The host test links a second
000730	# build of crc32.c with the boards' word size (the library's own Z_TESTW) under
000740	# the library's own name prefix (Z_PREFIX), with its own adapter
000750	# (adapter_zlib.c, ZLIB_W4). "make test" checks the size of its braid table:
000760	# 4 tables of 256 entries of 4 bytes (the host's own build: 8 tables), as in
000770	# the boards' images.
000780	ZLIB_W4 := -DZ_TESTW=4 -DZ_PREFIX -DZLIB_W4
000900	build/$(1)/lib_zlib_crc32_w4.o: $(GEN_OK) | build/$(1)
000910		gcc $(FLAGS_$(1)) -w $(INC) $(ZLIB_W4) -c $(LIBSRC_zlib_crc32) -o $$@
000920	build/$(1)/adapter_zlib_w4.o: adapter_zlib.c $(HDRS) | build/$(1)
000930		gcc $(FLAGS_$(1)) $(WARN) $(INC) $(ZLIB_W4) -c $$< -o $$@
001070		@nm -S build/host/lib_zlib_crc32_w4.o | grep -q ' 0*1000 [rR] crc_braid_table$$' \
001080		    || { echo "zlib with 4-byte words: crc_braid_table is not 4096 bytes"; exit 1; }
001090		@nm -S build/host/lib_zlib_crc32.o | grep -q ' 0*2000 [rR] crc_braid_table$$' \
001100		    || { echo "zlib as the host builds it: crc_braid_table is not 8192 bytes"; exit 1; }
