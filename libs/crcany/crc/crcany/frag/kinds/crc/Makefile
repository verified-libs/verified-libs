000180	GEN_OK += build/gen/ok
000280	INC += -Ibuild/gen/src
000370	LIBSRC_crcany_crc32    := build/gen/src/crc32iso_hdlc.c
000380	LIBSRC_crcany_crc16    := build/gen/src/crc16ibm_3740.c
000390	LIBSRC_crcany_crc8     := build/gen/src/crc8smbus.c
000450	LIBOBJ += crcany_crc32 crcany_crc16 crcany_crc8
000520	OWN_C   += adapter_crcany.c
000610	# crcany's generated code (generated.lock): crcadd built from the pinned
000620	# sources, run on crcany.models, the output checked against the hashes.
000630	CRCANY_SRC := $(addprefix $(LIBS)/crcany/,crcadd.c crcgen.c crc.c model.c)
000640	build/gen/ok: crcany.models generated.lock
000650		mkdir -p build/gen
000660		gcc -O2 -std=c99 -w -o build/gen/crcadd $(CRCANY_SRC)
000670		cd build/gen && ./crcadd -l -4 < ../../crcany.models
000680		cd build/gen/src && grep -v '^#' ../../../generated.lock | sha256sum --quiet -c
000690		touch $@
