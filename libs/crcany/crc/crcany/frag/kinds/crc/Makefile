000180	GEN_OK += build/gen/ok
000610	# crcany's generated code (generated.lock): crcadd built from the pinned
000620	# sources, run on crcany.models, the output checked against the hashes.
000630	CRCANY_SRC := $(addprefix $(LIBS)/crcany/,crcadd.c crcgen.c crc.c model.c)
000640	build/gen/ok: crcany.models generated.lock
000650		mkdir -p build/gen
000660		gcc -O2 -std=c99 -w -o build/gen/crcadd $(CRCANY_SRC)
000670		cd build/gen && ./crcadd -l -4 < ../../crcany.models
000680		cd build/gen/src && grep -v '^#' ../../../generated.lock | sha256sum --quiet -c
000690		touch $@
