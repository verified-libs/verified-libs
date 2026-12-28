# The cryptographic-primitives kind (kinds/crypto; made from the kind skeleton, README of kind-skeleton). Runs inside the
# toolchain image (run.sh), with the libraries fetched by fetch.sh mounted at LIBS.
#   make gen    the known answers' tables from the CAVP files and our generated lengths (bench/gen-vectors.py,
#               build/gen/); bench/onebuild.sh calls it before a board build. The AEAD primitives' from Wycheproof's
#               files, RFC 8439 and OpenSSL (bench/gen-aead.py), with the boards' vector block
#   make test   the host test (bench/hostbuild.py): every configuration of build.txt in a binary of its own, built
#               for x86_64, x86_64 with the address and undefined-behaviour sanitizers, and i386; results in
#               build/host/host-kat.json. ONLY=<adapter ...> for some configurations.
#   make large  the host-only large lengths (test_large.c: 2^29 bytes to 5 GiB, x86_64), build/host/host-large.json
# The libraries' lines are in build.txt (what each configuration is built from), not here.
LIBS ?= /libs
ONLY ?=
GEN_OK := build/gen/kat_cases.h build/gen/kat_aead_expected.json
NIST_OF = $(if $(shell awk -F'\t' -v o=" $(ONLY) " '(o ~ /^ *$$/ || index(o, " " $$1 " ")) && /prim=$(1)/ {print $$1; exit}' build.txt),build/gen/$(2))
NIST := $(call NIST_OF,aes-gcm,kat_aead_nist.bin) $(call NIST_OF,aes-ccm,kat_aead_nist_ccm.bin)

build/gen/kat_cases.h: bench/gen-vectors.py vectors/SHA256ShortMsg.rsp vectors/SHA256LongMsg.rsp vectors/SHA256Monte.rsp
	python3 -I bench/gen-vectors.py build/gen

build/gen/kat_aead_expected.json: bench/gen-aead.py vectors/rfc8439.txt vectors/wycheproof/chacha20_poly1305_test.json vectors/wycheproof/chacha20_counter_test.json bench/gcm_wrap_vectors.py vectors/wycheproof/aes_gcm_test.json vectors/wycheproof/aes_ccm_test.json
	python3 -I bench/gen-aead.py build/gen
# NIST's cases for AES-GCM and AES-CCM, the host test's alone: the archives come from "fetch.sh --vectors", never with a board build
build/gen/kat_aead_nist.bin: bench/gen-aead.py vectors/nist/gcmtestvectors.zip
	python3 -I bench/gen-aead.py --nist aes-gcm build/gen

build/gen/kat_aead_nist_ccm.bin: bench/gen-aead.py vectors/nist/ccmtestvectors.zip
	python3 -I bench/gen-aead.py --nist aes-ccm build/gen

gen: $(GEN_OK)

test: $(GEN_OK) $(NIST)
	LIBS=$(LIBS) python3 -I bench/hostbuild.py build/host $(ONLY)

large: $(GEN_OK) build/gen/large.h
	LIBS=$(LIBS) python3 -I bench/hostbuild.py --large build/host $(ONLY)

build/gen/large.h: bench/gen-vectors.py
	python3 -I bench/gen-vectors.py large build/gen

# the AEAD host test shown able to fail, and the boards' program run on the host (bench/test_aead_control.py,
# test_main_aead.py): no library needed
control: $(GEN_OK) build/gen/kat_aead_nist.bin build/gen/kat_aead_nist_ccm.bin
	python3 -I bench/test_aead_control.py
	python3 -I bench/test_main_aead.py

clean:
	rm -rf build
.PHONY: test large gen control clean
