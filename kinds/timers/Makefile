# The host tests of the software-timers kind (lab/plans/2026-11-28-timers-kind.md,
# step 1). Runs inside the toolchain image (run.sh), with the libraries of
# fetch.sh mounted at LIBS. Everything goes to build/ here.
#   make test       the scenario test (test_timers.c), plain and with ASan and
#                   UBSan, and the concurrency check (contract.c, plain: the
#                   trap flag and the sanitizers are not combined)
LIBS ?= /libs
WARN := -Wall -Wextra
B := build
MT   := $(LIBS)/multitimer
AT   := $(LIBS)/app_timer
EQ   := $(LIBS)/equeue
TOC  := $(LIBS)/timeout
LWIP := $(LIBS)/lwip/src
INC_LWIP := -Ishims/lwip -I$(LWIP)/include
RIOT := $(LIBS)/riot
# RIOT's headers, and ours for what a RIOT CPU would supply (shims/riot: no CPU, no threads)
INC_RIOT := -Ishims/riot -I$(RIOT)/sys/include -I$(RIOT)/core/include -I$(RIOT)/core/lib/include
TX := $(LIBS)/threadx
CTK := $(LIBS)/contiki-ng
NX := $(LIBS)/nuttx
# NuttX built alone: its own headers (its C library's too, so no host headers in this object: -nostdinc, with
# the compiler's own), our configuration (shims/nuttx), the sim architecture's headers as <arch/...> (a link in
# $(B)/nuttx_inc, as NuttX's build makes include/arch), and its sched directory
GCC_INC := $(shell $(CC) -print-file-name=include)
INC_NX := -nostdinc -isystem $(GCC_INC) -Ishims/nuttx -I$(B)/nuttx_inc -isystem $(NX)/include -I$(NX)/sched
CFLAGS := -O2 -g $(WARN) -I.
# the Rust timers (one crate per library: rust/embassy-time-queue, rust/rtic-time), linked here as one static library through
# rust/host, with a C interface (adapter_embassy.c, adapter_rtic.c); cargo --offline, the crates by path from LIBS.
# --cap-lints warn: path dependencies are not capped.
RUST_LIB := $(B)/rust/release/libvl_timers_host.a
$(RUST_LIB): rust/host/Cargo.toml rust/host/src/lib.rs $(wildcard rust/*/Cargo.toml rust/*/src/lib.rs)
	cd rust/host && RUSTFLAGS="--cap-lints warn" cargo build -q --offline --release --target-dir $(CURDIR)/$(B)/rust
SAN := -fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer

REF := ref ref_primask broken_modular broken_early broken_stop broken_past broken_unmask
DEF_ref :=
DEF_ref_primask := -DTIMER_PRIMASK=1
DEF_broken_modular := -DTIMER_BROKEN=1
DEF_broken_early := -DTIMER_BROKEN=2
DEF_broken_stop := -DTIMER_BROKEN=3
DEF_broken_past := -DTIMER_BROKEN=4
DEF_broken_unmask := -DTIMER_BROKEN=5

# one set of objects per flavour: plain (o) and sanitized (san)
define objs
$(B)/$(1)/ref_%.o: adapter_ref.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) $$(DEF_$$*) -c $$< -o $$@
$(B)/$(1)/test_timers.o: test_timers.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -c $$< -o $$@
$(B)/$(1)/adapter_multitimer.o: adapter_multitimer.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -I$(MT) -c $$< -o $$@
$(B)/$(1)/adapter_app_timer.o: adapter_app_timer.c adapter_app_timer.h timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
$(B)/$(1)/adapter_app_timer_cc.o: adapter_app_timer_cc.c adapter_app_timer.h timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
$(B)/$(1)/adapter_app_timer_fr.o: adapter_app_timer_fr.c adapter_app_timer.h timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
$(B)/$(1)/adapter_app_timer_rw.o: adapter_app_timer_rw.c adapter_app_timer.h timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -I$(AT) -c $$< -o $$@
$(B)/$(1)/adapter_equeue.o: adapter_equeue.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -DEQUEUE_PLATFORM_MBED -I$(EQ) -c $$< -o $$@
$(B)/$(1)/adapter_timeout.o: adapter_timeout.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -I$(TOC) -c $$< -o $$@
$(B)/$(1)/adapter_lwip.o: adapter_lwip.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) $(INC_LWIP) -I$(LWIP) -c $$< -o $$@
$(B)/$(1)/sys_arch.o: shims/lwip/sys_arch.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) $(INC_LWIP) -c $$< -o $$@
$(B)/$(1)/lib_memp.o: | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) $(INC_LWIP) -c $(LWIP)/core/memp.c -o $$@
$(B)/$(1)/adapter_riot_ztimer.o: adapter_riot_ztimer.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) $(INC_RIOT) -c $$< -o $$@
$(B)/$(1)/lib_ztimer_core.o: | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) $(INC_RIOT) -c $(RIOT)/sys/ztimer/core.c -o $$@
$(B)/$(1)/adapter_nuttx.o: adapter_nuttx.c timer.h shims/nuttx/nuttx/config.h $(B)/nuttx_inc/arch | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) $(INC_NX) -I. -c $$< -o $$@
$(B)/$(1)/adapter_threadx.o: adapter_threadx.c timer.h ports/host/tx_port.h | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) -I. -I$(TX) -I$(TX)/common/inc -Iports/host -DTX_TIMER_PROCESS_IN_ISR -DTX_DISABLE_ERROR_CHECKING -c $$< -o $$@
$(B)/$(1)/adapter_contiki.o: adapter_contiki.c timer.h shims/contiki/contiki-conf.h shims/contiki/sys/log.h shims/contiki/rtimer-arch.h | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) -I. -Ishims/contiki -I$(CTK)/os -c $$< -o $$@
$(B)/$(1)/adapter_embassy.o: adapter_embassy.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -c $$< -o $$@
$(B)/$(1)/adapter_rtic.o: adapter_rtic.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -c $$< -o $$@
$(B)/$(1)/contract.o: contract.c trial.h timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -c $$< -o $$@
LIBS_$(1) := $(addprefix $(B)/$(1)/,adapter_multitimer.o adapter_lwip.o sys_arch.o lib_memp.o adapter_riot_ztimer.o lib_ztimer_core.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_nuttx.o adapter_threadx.o adapter_contiki.o adapter_embassy.o adapter_rtic.o) $(RUST_LIB)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_cc.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_fr.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_rw.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_equeue.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_timeout.o)
$(B)/$(1)/test_timers: $(B)/$(1)/test_timers.o $(addprefix $(B)/$(1)/ref_,$(addsuffix .o,$(REF))) $$(LIBS_$(1))
	$$(CC) $(2) -o $$@ $$^ -lpthread -ldl
$(B)/$(1)/contract: $(B)/$(1)/contract.o $(B)/$(1)/ref_ref.o $(B)/$(1)/ref_ref_primask.o $(B)/$(1)/ref_broken_unmask.o $$(LIBS_$(1))
	$$(CC) $(2) -o $$@ $$^ -lpthread -ldl
$(B)/$(1):
	mkdir -p $$@
endef
# Generated code that a library needs before a build ("make gen"; bench/onebuild.sh, bench/costbuild.sh)
GEN :=
GEN += $(B)/nuttx_inc/arch
$(B)/nuttx_inc/arch:
	mkdir -p $(B)/nuttx_inc && ln -sfn $(NX)/arch/sim/include $@
gen: $(GEN)
.PHONY: gen
$(eval $(call objs,o,))
$(eval $(call objs,san,$(SAN)))

test: $(B)/o/test_timers $(B)/san/test_timers $(B)/o/contract
	./$(B)/o/test_timers; a=$$?; ./$(B)/san/test_timers; b=$$?; ./$(B)/o/contract; c=$$?; \
	echo "exit codes $$a $$b $$c"; [ $$a -eq 0 ] && [ $$b -eq 0 ] && [ $$c -eq 0 ]
.PHONY: test

clean:
	rm -rf build
.PHONY: clean
