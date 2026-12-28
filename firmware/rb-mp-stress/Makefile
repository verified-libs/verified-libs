# Build inside the pinned toolchain image (after ../nrf5340-rb-bench/fetch-libs.sh):
#   podman run --rm -v "$PWD/..":/work:Z -w /work/rb-mp-stress \
#       verified-libs/toolchain:2026-11-05 make MP_MODE=1
# Reuses the libraries and adapters of ../nrf5340-rb-bench and the board
# layer in ../common/<BOARD>. MP_MODE: 1 = MPSC, 2 = SPMC. Only the nRF5340
# has the second timer interrupt so far.
BOARD   ?= nrf5340
CODE    ?= flash
MP_MODE ?= 1
COMMON   = ../common/$(BOARD)
BENCH    = ../nrf5340-rb-bench
LIBS     = $(BENCH)/build/libs
PXQ      = $(LIBS)/pxq-ringbuffer-cortex/RingBuffer_PackedState
LWRB     = $(LIBS)/lwrb/lwrb/src
JNK0LE   = $(LIBS)/jnk0le-ringbuffer

include $(COMMON)/board.mk
OPT     ?= -O2
LTO     ?= 0
ifeq ($(LTO),1)
LTOF     = -flto
endif
COMMONF  = $(ARCH) $(OPT) $(LTOF) -g -Wall -Wextra -Wno-missing-field-initializers -DNDEBUG -ffreestanding \
           -ffunction-sections -fdata-sections -I. -I$(BENCH) -I$(COMMON) -DMP_MODE=$(MP_MODE) $(EXTRA)
CFLAGS   = $(COMMONF) -std=c11 -I$(LWRB)/include
CXXFLAGS = $(COMMONF) -std=c++20 -fno-exceptions -fno-rtti -fno-threadsafe-statics -I$(PXQ)
LD_flash = $(LD_FLASH)
LD_sram  = $(LD_SRAM)
ifneq ($(VAR3),)
LD_$(VAR3) = $(LD_VAR3)
endif
LDSCRIPT = $(LD_$(CODE))
ifeq ($(LDSCRIPT),)
$(error CODE=$(CODE) is not a code location of BOARD=$(BOARD))
endif
LDFLAGS  = $(ARCH) $(OPT) $(LTOF) $(LD_LIB_EXTRA) -nostartfiles --specs=nano.specs --specs=nosys.specs -Wl,--gc-sections \
           -T $(LDSCRIPT) -Wl,-Map=build/fw.map

# Library objects (WITH_EXTRA=1: extra/extra.mk adds the held-back MPSC
# libraries to EXTRA_OBJS; only then, so the default firmware is the same in
# the lab and in the public tree, and its records can be checked there).
ifeq ($(WITH_EXTRA),1)
include extra/extra.mk
COMMONF += -DWITH_EXTRA=1
endif

include $(COMMON)/../compiler.mk
include $(BENCH)/libs.mk
include ../common/libobjs.mk
# OWN=1 (main.c WITH_OWN; run.sh OWN=1; the owner's yes of 2026-12-09): the bench's own rows that had no stress
# result of their own, as MP library indices 9-11, with the bench's adapters (adapters_own, compiled as the bench
# compiles them). Per-library images only (ONLY=n). Without it the firmware of every board is unchanged.
ifeq ($(OWN),1)
ifeq ($(WITH_EXTRA),1)
$(error OWN=1 and WITH_EXTRA=1: one at a time)
endif
COMMONF += -DWITH_OWN
LIB_9  = build/own_lwrb_lock.o build/lwrb.o
LIB_10 = build/own_freertos_sb_crit.o $(filter-out build/w2_%,$(call lib_objs,w2_freertos_sb))
LIB_11 = build/own_pxq_xcore_mp.o
build/own_lwrb_lock.o: $(BENCH)/adapters_own/adapter_lwrb_lock.c $(BENCH)/bench.h | build
	$(CC_LIB) $(CFLAGS) -c $< -o $@
build/lwrb.o: $(LWRB)/lwrb/lwrb.c | build
	$(CC_LIB) $(CFLAGS) -c $< -o $@
build/own_freertos_sb_crit.o: $(BENCH)/adapters_own/adapter_freertos_sb_crit.c $(BENCH)/bench.h | build
	$(CC_LIB) $(CFLAGS) $(FRS_I) -c $< -o $@
build/own_pxq_xcore_mp.o: $(BENCH)/adapters_own/adapter_pxq_crosscore_mp.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
endif
# XLOCK=1 (main.c WITH_XLOCK; derived by ../common/use_modes.py from the configurations' slots, never typed; tools-v1.9):
# pxq's two-core forms with a lock that excludes the other core, as MP library indices 12-17, from the bench's adapter
# (adapters_own, compiled as the bench compiles it: the SIO spinlock on the RP2350 only). Per-library images only.
# Without it the firmware of every board is unchanged.
# MPMC=1 (main.c WITH_MPMC; derived by ../common/use_modes.py from the configurations' declared MPMC use, never typed;
# tools-v1.9): mode 3 (two producers and two consumers, the multiset check) and its table. Without it the firmware of
# every board is unchanged.
ifeq ($(MPMC),1)
COMMONF += -DWITH_MPMC
endif
# DRAIN_BOUND=1 (main.c; tools-v1.10.4): the bounded drain; campaign.sh sets it for every new campaign
ifeq ($(DRAIN_BOUND),1)
COMMONF += -DDRAIN_BOUND=1
endif
ifeq ($(XLOCK),1)
ifeq ($(WITH_EXTRA),1)
$(error XLOCK=1 and WITH_EXTRA=1: one at a time)
endif
COMMONF += -DWITH_XLOCK
LIB_12 = build/own_pxq_xcl.o
LIB_13 = build/own_pxq_xcl.o
LIB_14 = build/own_pxq_xcl.o
LIB_15 = build/own_pxq_xcl.o
LIB_16 = build/own_pxq_xcl.o
LIB_17 = build/own_pxq_xcl.o
build/own_pxq_xcl.o: $(BENCH)/adapters_own/adapter_pxq_crosscore_lock.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -DPXQ_SIO=$(if $(filter rp2350,$(BOARD)),1,0) -c $< -o $@
endif
# EMBCH=1 (main.c WITH_EMBCH; derived by ../common/use_modes.py from the configuration's slot, never typed;
# tools-v1.10.6): embassy-sync Channel as MP library 18, from ../rust-adapters built with --cfg vl_embch
# (../common/rust.mk). Per-library images only. Without it the firmware of every board is unchanged.
ifeq ($(EMBCH),1)
ifeq ($(WITH_EXTRA),1)
$(error EMBCH=1 and WITH_EXTRA=1: one at a time)
endif
COMMONF += -DWITH_EMBCH
LIB_18 = build/rust_embassy.o
endif
# Rust ring buffers (../rust-adapters): toolchain image 2026-11-13 or later
# one Rust crate per library (../rust-adapters/<crate>, the reviewer's ruling of 2026-12-14): an image's crate by its index
RUST_CRATE_5 = heapless
RUST_CRATE_18 = embassy
RUST_CRATE ?= $(RUST_CRATE_$(ONLY))
include ../common/rust.mk

# One firmware per library: ONLY=n links the harness with library n's objects
# alone (main.c ONLY_LIB; the index is the MP library index of main.c's
# MP_LIB_*, the same in both modes). Without ONLY: every library in one
# image, as before.
HARNESS = build/main.o build/startup.o build/bench_heap.o build/bench_heap_cpp.o $(LIB_RT_OBJS)
LIB_0 = build/adapters_mp.o
LIB_1 = build/adapters_mp.o
LIB_2 = $(call lib_objs,w2_riot_tsrb)
LIB_3 = $(call lib_objs,w2_wizard97_primask)
LIB_4 = build/adapter_lockfree_mpmc.o
LIB_5 = build/rust_heapless.o
LIB_6 = build/adapters_mp.o
# the control, index 7 (tools-v1.7, the reviewer, 2026-12-10): the tools' own SPSC queue (adapter_control.c);
# MP_CONTROL=earlier only to rebuild the records made before tools-v1.7 with the SPSC queue they used (its source is
# on a branch that is not shown: only a tree joined with it builds that)
MP_CONTROL ?= tools
ifeq ($(MP_CONTROL),tools)
LIB_7 = build/adapter_control.o
else ifeq ($(MP_CONTROL),earlier)
LIB_7 = build/adapter_jnk0le.o
else
$(error MP_CONTROL must be tools or earlier)
endif
CONTROL_DEF = -DMP_CONTROL_ADAPTER=$(patsubst build/%.o,%,$(LIB_7))
ifeq ($(WITH_EXTRA),1)
LIB_8 = $(EXTRA_OBJS)
endif
ALL_LIB_OBJS = $(sort $(LIB_0) $(LIB_1) $(LIB_2) $(LIB_3) $(LIB_4) $(LIB_6) $(LIB_7) $(LIB_8)) $(RUST_OBJS)
ifeq ($(ONLY),)
OBJS = $(HARNESS) $(ALL_LIB_OBJS)
LINK_RUST = $(RUST_LINK)
ELF = build/fw.elf
else
ifeq ($(LIB_$(ONLY)),)
$(error ONLY=$(ONLY) is not an MP library index (0..7, 8 with WITH_EXTRA=1, 9-11 with OWN=1, 12-17 with XLOCK=1))
endif
# Output per library: build/lib<n>/ (fw.elf, fw.map, fw.lst). SLOT_BASE and
# SLOT_LEN: the flash region the image is linked for (../common/bundle.py);
# without them the image starts at the board's flash base.
LO   = build/lib$(ONLY)
ELF  = $(LO)/fw.elf
OBJS := $(subst build/main.o,$(LO)/main.o,$(HARNESS)) $(LIB_$(ONLY))
LINK_RUST = $(if $(filter $(RUST_OBJS),$(OBJS)),$(RUST_LINK))
ifneq ($(SLOT_BASE),)
$(LO)/slot.ld: $(LDSCRIPT) | build
	mkdir -p $(LO)
	sed -E 's/^([[:space:]]*FLASH[[:space:]]+\(rx\)[[:space:]]*:[[:space:]]*)ORIGIN = [^,]+, LENGTH = [^[:space:]]+/\1ORIGIN = $(SLOT_BASE), LENGTH = $(SLOT_LEN)/' $< > $@
	grep -q 'ORIGIN = $(SLOT_BASE), LENGTH = $(SLOT_LEN)' $@ || { echo "$<: no FLASH region to move" >&2; rm -f $@; exit 1; }
LDSCRIPT := $(LO)/slot.ld
# no page alignment: otherwise the ELF headers are loaded in front of the
# image's first section, into the flash below the slot (the stub)
SLOT_LDF = -Wl,-n
endif
endif
.DEFAULT_GOAL := $(ELF)

$(ELF): $(OBJS) $(if $(LINK_RUST),$(RUST_LIB)) $(LDSCRIPT)
	mkdir -p $(dir $@)
	arm-none-eabi-g++ $(subst build/fw.map,$(dir $@)fw.map,$(LDFLAGS)) $(SLOT_LDF) $(OBJS) $(LINK_RUST) -o $@
	arm-none-eabi-size $@
	arm-none-eabi-objdump -d -C $@ > $(dir $@)fw.lst

build/main.o: main.c $(BENCH)/bench.h $(wildcard $(COMMON)/*.h ../common/*.h) | build
	arm-none-eabi-gcc $(CFLAGS) $(CONTROL_DEF) -c $< -o $@
build/lib%/main.o: main.c $(BENCH)/bench.h $(wildcard $(COMMON)/*.h ../common/*.h) | build
	mkdir -p $(dir $@)
	arm-none-eabi-gcc $(CFLAGS) $(CONTROL_DEF) -DONLY_LIB=$*u -c $< -o $@
build/startup.o: $(COMMON)/startup.c | build
	arm-none-eabi-gcc $(CFLAGS) -fno-lto -fno-tree-loop-distribute-patterns -c $< -o $@
# DNedic/lockfree MPMC queue, with the settings its README gives for embedded.
LOCKFREE = $(LIBS)/lockfree-dnedic
build/adapter_lockfree_mpmc.o: adapter_lockfree_mpmc.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(filter-out -ffreestanding,$(CXXFLAGS)) -DLOCKFREE_CACHE_COHERENT=false -DLOCKFREE_CACHELINE_LENGTH=64 -I$(LOCKFREE) -c $< -o $@
build/adapter_control.o: adapter_control.c $(BENCH)/bench.h | build
	$(CC_LIB) $(CFLAGS) -c $< -o $@
build/adapters_mp.o: adapters_mp.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -c $< -o $@
build/adapter_jnk0le.o: $(BENCH)/adapter_jnk0le.cpp $(BENCH)/bench.h | build
	$(CXX_LIB) $(CXXFLAGS) -I$(JNK0LE) -c $< -o $@

build:
	mkdir -p build

clean:
	rm -rf build/*.o build/fw.* build/rust build/lib[0-9]* build/boot* build/bundle*

.PHONY: clean

# make print-VAR: a variable's value (../common/bundle.py)
print-%:
	@echo '$($*)'
