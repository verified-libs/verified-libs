# The host tests of the software-timers kind (lab/plans/2026-11-28-timers-kind.md,
# step 1). Runs inside the toolchain image (run.sh), with the libraries of
# fetch.sh mounted at LIBS. Everything goes to build/ here.
#   make test       the scenario test (test_timers.c), plain and with ASan and
#                   UBSan, and the concurrency check (contract.c, plain: the
#                   trap flag and the sanitizers are not combined)
LIBS ?= /libs
WARN := -Wall -Wextra
B := build
CORO := $(LIBS)/embedded-coro
MB   := $(LIBS)/mbed-ticker
INC_MB := -Ishims/mbed -I$(MB)/hal/include -I$(MB)/platform/include -DMBED_CONF_TARGET_CUSTOM_TICKERS=1
MT   := $(LIBS)/multitimer
AT   := $(LIBS)/app_timer
EQ   := $(LIBS)/equeue
TOC  := $(LIBS)/timeout
LWIP := $(LIBS)/lwip/src
INC_LWIP := -Ishims/lwip -I$(LWIP)/include
TX := $(LIBS)/threadx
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
$(B)/$(1)/adapter_coro_htimer.o: adapter_coro_htimer.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -I$(CORO)/inc -c $$< -o $$@
$(B)/$(1)/adapter_coro_timer.o: adapter_coro_timer.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -I$(CORO)/inc -c $$< -o $$@
$(B)/$(1)/lib_co_htimer.o: | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) -I$(CORO)/inc -c $(CORO)/src/co_htimer.c -o $$@
$(B)/$(1)/lib_co_timer.o: | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) -I$(CORO)/inc -c $(CORO)/src/co_timer.c -o $$@
$(B)/$(1)/lib_coro.o: | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) -I$(CORO)/inc -c $(CORO)/src/coro.c -o $$@
$(B)/$(1)/lib_co_sync.o: | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) -I$(CORO)/inc -c $(CORO)/src/co_sync.c -o $$@
$(B)/$(1)/adapter_mbed_ticker.o: adapter_mbed_ticker.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) $(INC_MB) -DVL_NARROW -c $$< -o $$@
$(B)/$(1)/lib_mbed_ticker_api.o: | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) $(INC_MB) -c $(MB)/hal/source/mbed_ticker_api.c -o $$@
$(B)/$(1)/lib_mbed_critical.o: | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) $(INC_MB) -c $(MB)/platform/source/mbed_critical.c -o $$@
$(B)/$(1)/adapter_wheel_machines.o: adapter_wheel_machines.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -DVL_HOST -c $$< -o $$@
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
$(B)/$(1)/adapter_threadx.o: adapter_threadx.c timer.h ports/host/tx_port.h | $(B)/$(1)
	$$(CC) -O2 -g -w $(2) -I. -I$(TX) -I$(TX)/common/inc -Iports/host -DTX_TIMER_PROCESS_IN_ISR -DTX_DISABLE_ERROR_CHECKING -c $$< -o $$@
$(B)/$(1)/adapter_embassy.o: adapter_embassy.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -c $$< -o $$@
$(B)/$(1)/adapter_rtic.o: adapter_rtic.c timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -c $$< -o $$@
$(B)/$(1)/contract.o: contract.c trial.h timer.h | $(B)/$(1)
	$$(CC) $$(CFLAGS) $(2) -c $$< -o $$@
LIBS_$(1) :=
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_coro_htimer.o adapter_coro_timer.o lib_co_htimer.o lib_co_timer.o lib_coro.o lib_co_sync.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_mbed_ticker.o lib_mbed_ticker_api.o lib_mbed_critical.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_wheel_machines.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_multitimer.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_lwip.o sys_arch.o lib_memp.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_embassy.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_cc.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_fr.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_app_timer_rw.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_equeue.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_rtic.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_threadx.o)
LIBS_$(1) += $(addprefix $(B)/$(1)/,adapter_timeout.o)
LIBS_$(1) += $(RUST_LIB)   # after every object that calls it
$(B)/$(1)/test_timers: $(B)/$(1)/test_timers.o $(addprefix $(B)/$(1)/ref_,$(addsuffix .o,$(REF))) $$(LIBS_$(1))
	$$(CC) $(2) -o $$@ $$^ -lpthread -ldl
$(B)/$(1)/contract: $(B)/$(1)/contract.o $(B)/$(1)/ref_ref.o $(B)/$(1)/ref_ref_primask.o $(B)/$(1)/ref_broken_unmask.o $$(LIBS_$(1))
	$$(CC) $(2) -o $$@ $$^ -lpthread -ldl
$(B)/$(1):
	mkdir -p $$@
endef
# Generated code that a library needs before a build ("make gen"; bench/onebuild.sh, bench/costbuild.sh)
GEN :=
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
