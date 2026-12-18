# Results: fixed-block memory pools

The results of one of the kinds of library ([all kinds](kinds.md)).

Cycles and bytes of fixed-block memory pools on six boards, alloc and free
in six patterns, measured in one context; every number comes from a record.
Every number is the range over eight placements of the code: two rows whose
ranges overlap are not told apart. The same numbers by board, pattern and
cache:

**[Compare them with your own weights →](compare-pools.html)**

Each part below opens with a click. In each board's first table the last
column is what each library documents about use from interrupts, with its
source: documented, not tested ([method](method-pools.md)).

<details id="what-was-measured" markdown="1">
<summary><strong>What was measured</strong>: what a pool is here, the pool's shape, what every call was checked for</summary>

A pool here is a library that hands out blocks of one size from storage
fixed at start, with `alloc` (a block, or none left) and `free`. One pool
shape is measured: 32 blocks of 32 bytes. Every number comes from a record
under [`records/pools`](../../records/README.md) and is a fact about the
pinned version, the configuration and the board it names, not a general
ranking.

Every call was checked on the board, outside the timed window: a block is
given exactly when fewer than 32 are held, lies in the pool at the promised
alignment and is not held already, its pattern is intact at its free, the
canaries around the pool are intact, and all blocks come back at the end
([method](method-pools.md)). A run with a fault gives no record.

</details>

<details id="how-to-read-the-tables" markdown="1">
<summary><strong>How to read the tables</strong>: the columns, the patterns, our two rows</summary>

Per board one fold-out: a table of bytes, init, and the pattern `pair`
(alloc, then free of the same block, the pool almost empty: the common use
in a driver), with the cache on and off; inside it a second fold-out with
every pattern: a table of bytes and init, and one table per pattern. One
row per configuration, in the order of
[`kinds/pools/configs.txt`](../../kinds/pools/configs.txt); the order is not
a ranking. Each configuration's name links to its record.

- **Cycles**: the mean of the scenario's calls, the first call included, in
  CPU cycles with the counter-read overhead subtracted, as the range over
  eight placements of the code (min–max), first pass. Two rows differ only
  where their ranges do not overlap.
- **The scenarios**: `pair` (alloc, then free of the same block, the pool
  almost empty), `pair_full` (the same with 31 of the 32 blocks held),
  `fill_drain_lifo` and `fill_drain_fifo` (32 allocs, then 32 frees in
  reverse or in the same order), `mixed` (a fixed-seed sequence, the pool
  between 25 % and 75 % full), `empty` (alloc on an exhausted pool, which
  must fail). `init` is one call.
- **Flash bytes**: the library's and the adapter's code and constant data,
  measured in the board's own images at `-O2` (what the image has that an
  image with a pool that does nothing has not;
  [the kind's README](../../kinds/pools/README.md), "Sizes"). **RAM bytes**:
  what the pool needs beyond the 32 blocks of 32 bytes and the canaries
  around them: its control data and any overhead per block.
- **Pin**: the version measured ([`kinds/pools/libs.lock`](../../kinds/pools/libs.lock)).
  MemoryPool is measured at a commit that is not a release; the
  [method page](method-pools.md) says why.
- **Lock as built**: what the library takes around a call in the build
  measured, from [the kind's README](../../kinds/pools/README.md).
- **Documented use from interrupts (not tested)**: the library's own
  words about use from interrupts or threads, with their source
  ([`kinds/pools/claims.tsv`](../../kinds/pools/claims.tsv)). This series
  does not test them.
- **Our two rows**, not libraries: the reference free list with interrupts
  off, labelled in its name cell; and, as the last row of every table, the
  reference free list itself, the baseline timed in the same images.

</details>

<!-- table:pools -->

15 libraries and 1 configuration of ours on 6 boards, 94 records; series at commits `23a883cc8d8b`, `bf674e2f12e9`, `f12caf72e130`, `fbe87f85304d`.

<div class="onectx"><strong>Use from interrupts was tested</strong> in a series of its own, the concurrency series: an interrupt at every cycle of a call, on every board, with controls that must be caught (<a href="method-pools.html#use-from-interrupts">method</a>). What it observed is in each board's fold-out "Use from interrupts"; a library used in a way it does not document is never called failing. The numbers in the tables are of one context.</div>

<details id="nrf5340-dk" markdown="1">
<summary><strong>nRF5340 DK</strong>, 64 MHz, method version 3: 15 configurations and a row of ours, <code>pair</code> alloc 10–90 cycles with the cache on</summary>

nRF5340 DK, application core (Cortex-M33), 64 MHz. Method version 3, at 64 MHz, with the board's option registers in every record.

<div class="onectx"><strong>Use from interrupts was tested</strong> in a series of its own, the concurrency series: an interrupt at every cycle of a call, on every board, with controls that must be caught (<a href="method-pools.html#use-from-interrupts">method</a>). What it observed is in each board's fold-out "Use from interrupts"; a library used in a way it does not document is never called failing. The numbers in the tables are of one context.</div>

Pattern `pair`: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call, and of the one call of init: the range over the eight placements, first pass. Flash: code and constants; RAM: beyond the blocks and their canaries.

| Configuration · pin | Tools | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | alloc, cache on | free, cache on | alloc, cache off | free, cache off | Documented use from interrupts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) · 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | tools v1.19.0 | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 560 | 4 | 127–146 | 204–225 | 55 | 41 | 108–124 | 86–94 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) · v2.1.0, 497b465 | tools v1.19.0 | ALLOC_LOCK_NONE, the library's default without threads | 336 | 45 | 91–101 | 141–166 | 69 | 73 | 153–170 | 150–173 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) · v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | tools v1.19.0 | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 288 | 24 | 296–310 | 737–783 | 34 | 66 | 77–105 | 122–151 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) · release/v5.2, 4ccd1a3 | tools v1.20.0 | none (cooperative processes) | 232 | 44 | 852–858 | 1690–1709 | 33 | 46 | 68–76 | 96–111 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) · 20.49.0, 7d604f2 (the ring buffers' pin) | tools v1.20.0 | none (the header documents none) | 176 | 25 | 81–93 | 150–172 | 42 | 14 | 84–94 | 42–59 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] · e1b4a3f (the ring buffers' pin, version 0.9.4) | tools v1.21.1 | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ | 262 | 132 | 475–486 | 1162–1237 | 30 | 35 | 64–72 | 82–93 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) · STABLE-2_2_1_RELEASE, 77dcd25 | tools v1.19.0 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 236 | 20 | 333–349 | 765–833 | 43 | 68 | 110–131 | 137–156 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) · main 5073178 (unreleased; after v0.1.0) | tools v1.19.0 | none on the boards; std::mutex on the host | 124 | 5 | 932–945 | 2125–2133 | 11 | 10 | 39–51 | 38–58 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] · 8ae5a2c (no release; "v0.1.0" in its commit message) | tools v1.21.13 | none: one context | 200 | 36 | 325–335 | 745–777 | 22 | 38 | 64–73 | 81–86 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 392 | 136 | 999–1002 | 1887–2298 | 90 | 200 | 202–233 | 286–718 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 388 | 136 | 1000–1005 | 2181–2310 | 82 | 199 | 213–220 | 283–718 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 384 | 136 | 993–1006 | 1887–2298 | 89 | 200 | 202–231 | 286–718 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 312 | 136 | 996–1008 | 2181–2310 | 40 | 199 | 121–138 | 283–718 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) · 9c9a6ab (the ring buffers' pin) | tools v1.20.0 | none | 128 | 8 | 1175–1188 | 3348–3573 | 10 | 57 | 31–49 | 132–160 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) · v6.5.2.202603b_rel, b2868c3 | tools v1.21.7 | interrupts off (TX_DISABLE), the release's port for each core | 732 | 192 | 691–707 | 1112–1167 | 76 | 40–41 | 128–141 | 97–109 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 264–272 | 712–755 | 14 | 12 | 42–59 | 40–59 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | none | – | – | 257 | 729 | 10 | 9 | 49 | 37 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

The same numbers with your own weights: the [comparison page for this board](compare-pools.html#board=nrf5340dk&scen=pair).

<details id="nrf5340-dk-use-from-interrupts" markdown="1">
<summary>Use from interrupts on this board (the concurrency series)</summary>

**Use from interrupts.** What the concurrency series observed with an interrupt at every cycle of the main context's alloc or free, cache off and on, in the classes of its method: within the library's documentation (passed, or a finding), ours, outside the library's documentation (only what was observed), and our controls, which must be caught. The longest wait of an interrupt is shown where the configuration takes interrupts off as built. Not part of any score. A library is tested only in the use its documentation covers: where it documents no use from interrupts, the cell is “not applicable”.

built here with ALLOC_LOCK_CMSIS_RTOS2 against CMSIS 6 headers (af1b110), no kernel linked, -D__PROGRAM_START=_start as CMSIS sets for picolibc (the project's own build of this option uses CMSIS 5 headers and -D__PROGRAM_START=1); the option's code only saves PRIMASK and masks interrupts (the concurrency series, bundle 301)

C_Allocator has two rows: the build the one-context numbers come from (no lock, the library's default on a bare-metal toolchain) and a build of its own with its lock option ALLOC_LOCK_CMSIS_RTOS2, which is not timed in one context.

memx has two rows: as it is (no lock; an interrupt handler and the main loop sharing it are outside its documentation) and with the protection its documentation asks for (interrupts off, in our adapter).

pool-allocator has two rows: as it is (no lock; two writers are outside its documentation) and with the exclusion its documentation asks of the caller for two writers (an interrupt mask, in our adapter).

| Configuration | Tools | Documented use from interrupts | Observed in the concurrency series | Trials | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) | [<span class="v-ok">passed</span>: nothing observed in 63736 trials](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-isr-2026-12-13/nrf5340.json) (2026-12-13, tools v1.18.1) | 63736 | 47 of 164 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) | not applicable | – | – |
| [C_Allocator fb_allocator, ALLOC_LOCK_CMSIS_RTOS2 (C)](../../records/pools-isr/b301/nrf5340/adapter_c_allocator_lock.json); a build of its own, not timed above | tools v1.19.0 | ALLOC_LOCK_CMSIS_RTOS2  Cortex-M PRIMASK interrupt masking (CMSIS-Core), for any CMSIS-RTOS2 kernel (RTX5, FreeRTOS, ...). ... With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc()/ALLOC_Free() may also be called from an interrupt. (source: src/LockGuard.h:20-21, :30-32 at 497b465) | [<span class="v-ok">passed</span>: nothing observed in 93524 trials; an interrupt waited at most 69 cycles with the cache off, 34 with it on](../../records/pools-isr/b301/nrf5340/adapter_c_allocator_lock.json) | 93524 | 40 of 129 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) | [<span class="v-ok">passed</span>: nothing observed in 67708 trials](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-isr-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | 67708 | 50 of 111 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] | tools v1.21.1 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) | [<span class="v-ok">passed</span>: nothing observed in 54108 trials](../../records/pools-isr/nrf5340/adapter_heapless.json) | 54108 | 34 of 91 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) | [<span class="v-ok">passed</span>: nothing observed in 77936 trials; an interrupt waited at most 60 cycles with the cache off, 28 with it on](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-isr-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | 77936 | 23 of 88 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) | not applicable | – | – |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | not applicable | – | – |
| [memx, interrupts off (C)](../../records/pools-isr/nrf5340/adapter_memx_lock.json); a build of its own, not timed above | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | [<span class="v-ok">passed</span>: nothing observed in 60680 trials; an interrupt waited at most 69 cycles with the cache off, 41 with it on](../../records/pools-isr/nrf5340/adapter_memx_lock.json) | 60680 | 7 of 87 |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear, interrupts off (C)](../../records/pools-isr/nrf5340/adapter_aajll_lock.json); a build of its own, not timed above | tools v1.21.13 | "Two writers could both read the same flag as free and both claim the slot, so writers that share a pool need the caller's own exclusion, such as a mutex or a masked interrupt." (source: docs/design.md:51 at 54d9610) | [<span class="v-ok">passed</span>: nothing observed in 241097 trials; an interrupt waited at most 1078 cycles with the cache off, 486 with it on](../../records/pools-isr/nrf5340/adapter_aajll_lock.json) | 241097 | 37 of 136 |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) | [<span class="v-ok">passed</span>: nothing observed in 74384 trials; an interrupt waited at most 44 cycles with the cache off, 21 with it on](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-isr-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | 74384 | 29 of 275 |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) | [<span class="v-ok">passed</span>: nothing observed in 43736 trials; an interrupt waited at most 28 cycles with the cache off, 15 with it on](../../records/pools-isr/nrf5340/adapter_ref_primask.json) | 43736 | 4 of 42 |
| reference free list (ours; the baseline, timed in the same images; not a library); the control without a lock | tools v1.2 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) | [<span class="v-ok">caught</span> in 784 of 42048 trials](../../records/pools-isr/nrf5340/adapter_ref.json) | 42048 | 12 of 36 |
| broken: interrupts on too early in alloc (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 1428 of 43248 trials; an interrupt waited at most 26 cycles with the cache off, 13 with it on](../../records/pools-isr/nrf5340/adapter_broken_isr_alloc.json) | 43248 | 7 of 37 |
| broken: interrupts on too early in free (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 1260 of 43960 trials; an interrupt waited at most 28 cycles with the cache off, 15 with it on](../../records/pools-isr/nrf5340/adapter_broken_isr_free.json) | 43960 | 6 of 37 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nrf5340-dk-every-pattern" markdown="1">
<summary>Every pattern on this board: bytes and init, and <code>pair</code>, <code>pair_full</code>, <code>fill_drain_lifo</code>, <code>fill_drain_fifo</code>, <code>mixed</code>, <code>empty</code></summary>

**Bytes and init.** Flash: the library's and the adapter's code and constants at `-O2`, measured in the board's images; RAM: beyond the 32 blocks of 32 bytes and the canaries. Init: cycles of one call that creates the pool in the adapter's storage, the range over the eight placements, first pass.

| Configuration | Tools | Library | Pin | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | Documented use from interrupts |
|---|---|---|---|---|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | embassy-rs/atomic-pool | 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 560 | 4 | 127–146 | 204–225 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | endurodave/C_Allocator | v2.1.0, 497b465 | ALLOC_LOCK_NONE, the library's default without threads | 336 | 45 | 91–101 | 141–166 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | CMSIS-RTX | v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 288 | 24 | 296–310 | 737–783 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | Contiki-NG | release/v5.2, 4ccd1a3 | none (cooperative processes) | 232 | 44 | 852–858 | 1690–1709 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | ETL | 20.49.0, 7d604f2 (the ring buffers' pin) | none (the header documents none) | 176 | 25 | 81–93 | 150–172 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] | tools v1.21.1 | heapless | e1b4a3f (the ring buffers' pin, version 0.9.4) | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ | 262 | 132 | 475–486 | 1162–1237 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | lwIP | STABLE-2_2_1_RELEASE, 77dcd25 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 236 | 20 | 333–349 | 765–833 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | bertmelis/MemoryPool | main 5073178 (unreleased; after v0.1.0) | none on the boards; std::mutex on the host | 124 | 5 | 932–945 | 2125–2133 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] | tools v1.21.13 | Luhaosong001/memx | 8ae5a2c (no release; "v0.1.0" in its commit message) | none: one context | 200 | 36 | 325–335 | 745–777 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 392 | 136 | 999–1002 | 1887–2298 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 388 | 136 | 1000–1005 | 2181–2310 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 384 | 136 | 993–1006 | 1887–2298 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 312 | 136 | 996–1008 | 2181–2310 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | RIOT | 9c9a6ab (the ring buffers' pin) | none | 128 | 8 | 1175–1188 | 3348–3573 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | Eclipse ThreadX | v6.5.2.202603b_rel, b2868c3 | interrupts off (TX_DISABLE), the release's port for each core | 732 | 192 | 691–707 | 1112–1167 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | – | – | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 264–272 | 712–755 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | – | – | none | – | – | 257 | 729 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

**`pair`**: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 55 | 41 | 108–124 | 86–94 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 69 | 73 | 153–170 | 150–173 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 34 | 66 | 77–105 | 122–151 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 33 | 46 | 68–76 | 96–111 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 42 | 14 | 84–94 | 42–59 |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] | tools v1.21.1 | 30 | 35 | 64–72 | 82–93 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 43 | 68 | 110–131 | 137–156 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 39–51 | 38–58 |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] | tools v1.21.13 | 22 | 38 | 64–73 | 81–86 |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] | tools v1.21.13 | 90 | 200 | 202–233 | 286–718 |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 82 | 199 | 213–220 | 283–718 |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] | tools v1.21.13 | 89 | 200 | 202–231 | 286–718 |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] | tools v1.21.13 | 40 | 199 | 121–138 | 283–718 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 57 | 31–49 | 132–160 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 76 | 40–41 | 128–141 | 97–109 |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 42–59 | 40–59 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 49 | 37 |

**`pair_full`**: the same with 31 of the 32 blocks held. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 55 | 41 | 108–124 | 86–94 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 69 | 73 | 153–170 | 150–173 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 34 | 66 | 77–105 | 122–151 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 281 | 263 | 688–758 | 716–750 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 40 | 14 | 83–92 | 42–59 |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] | tools v1.21.1 | 30 | 35 | 64–72 | 82–93 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 43 | 68 | 110–131 | 137–156 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 39–51 | 38–58 |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] | tools v1.21.13 | 22 | 41 | 64–73 | 81–89 |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] | tools v1.21.13 | 522 | 200 | 1164–1252 | 286–718 |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 453 | 199 | 1146–1238 | 283–718 |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] | tools v1.21.13 | 523 | 200 | 1163–1254 | 286–718 |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] | tools v1.21.13 | 350 | 199 | 851–1083 | 283–718 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 57 | 31–49 | 132–160 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 76 | 40–41 | 128–141 | 97–109 |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 42–59 | 40–59 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 49 | 37 |

**`fill_drain_lifo`**: 8 times: 32 allocs, then 32 frees in reverse order. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 55 | 41 | 108–124 | 86–94 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 69 | 73 | 153–170 | 150–173 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 34 | 66 | 77–105 | 122–151 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 157 | 154 | 378–417 | 406–424 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 41 | 14 | 83–93 | 42–59 |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] | tools v1.21.1 | 30 | 35 | 64–72 | 82–93 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 43 | 68 | 110–131 | 137–156 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 39–51 | 38–58 |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] | tools v1.21.13 | 22 | 40 | 64–73 | 81–88 |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] | tools v1.21.13 | 90 | 200 | 202–233 | 286–718 |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 82 | 199 | 213–220 | 283–718 |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] | tools v1.21.13 | 306 | 200 | 682–742 | 286–718 |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] | tools v1.21.13 | 195 | 199 | 494–602 | 283–718 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 57 | 31–49 | 132–160 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 76 | 40–41 | 128–141 | 97–109 |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 42–59 | 40–59 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 49 | 37 |

**`fill_drain_fifo`**: 8 times: 32 allocs, then 32 frees in the order of the allocs. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 55 | 41–42 | 108–124 | 86–94 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 69 | 73–74 | 153–170 | 150–173 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 34 | 66 | 77–105 | 122–151 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 157 | 154 | 378–417 | 406–424 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 41 | 14 | 83–93 | 42–59 |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] | tools v1.21.1 | 30–31 | 35–36 | 64–72 | 82–93 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 43 | 68 | 110–131 | 137–156 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 39–51 | 38–58 |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] | tools v1.21.13 | 22 | 40 | 64–73 | 81–88 |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] | tools v1.21.13 | 90 | 200 | 202–233 | 286–718 |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 82 | 199 | 213–220 | 283–718 |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] | tools v1.21.13 | 306 | 200 | 682–742 | 286–718 |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] | tools v1.21.13 | 195 | 199 | 494–602 | 283–718 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 57 | 31–49 | 132–160 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 76 | 40–41 | 128–141 | 97–109 |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 42–59 | 40–59 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 49 | 37 |

**`mixed`**: 512 calls from a fixed seed, the pool between 25 % and 75 % full. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 55–56 | 41 | 108–124 | 86–94 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 69–70 | 73–74 | 153–170 | 150–173 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 35–36 | 66–67 | 77–105 | 122–151 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 108–110 | 112–113 | 256–283 | 283–298 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 41 | 14 | 83–93 | 42–59 |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] | tools v1.21.1 | 30 | 35–39 | 64–72 | 82–93 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 44–45 | 69–70 | 110–131 | 137–156 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 39–51 | 38–58 |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] | tools v1.21.13 | 22 | 40 | 64–73 | 81–88 |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] | tools v1.21.13 | 95 | 200 | 213–244 | 286–718 |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 86 | 199 | 223–230 | 283–718 |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] | tools v1.21.13 | 221 | 200 | 493–541 | 286–718 |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] | tools v1.21.13 | 134 | 199 | 354–413 | 283–718 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 57 | 31–49 | 132–160 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 76 | 40–41 | 128–141 | 97–109 |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 42–59 | 40–59 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 49 | 37 |

**`empty`**: 256 allocs on an exhausted pool, each of which must fail; no free. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/nrf5340.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 45–46 | – | 92–101 | – |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/nrf5340.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 77–78 | – | 206–238 | – |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/nrf5340.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 24 | – | 69–82 | – |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/nrf5340.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 283 | – | 698–781 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/nrf5340.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 13 | – | 52–66 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/nrf5340/adapter_heapless.json)[5] | tools v1.21.1 | 28 | – | 70–77 | – |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/nrf5340.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 39 | – | 108–127 | – |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/nrf5340.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 10 | – | 38–51 | – |
| [memx (C)](../../records/pools/nrf5340/adapter_memx.json)[8] | tools v1.21.13 | 16 | – | 61–68 | – |
| [pool-allocator, hash (C)](../../records/pools/nrf5340/adapter_aajll_hash.json)[9] | tools v1.21.13 | 501 | – | 1113–1194 | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/nrf5340/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 432 | – | 1096–1183 | – |
| [pool-allocator, linear (C)](../../records/pools/nrf5340/adapter_aajll.json)[11] | tools v1.21.13 | 500 | – | 1108–1192 | – |
| [pool-allocator, linear, volatile (C)](../../records/pools/nrf5340/adapter_aajll_vol.json)[12] | tools v1.21.13 | 337 | – | 804–1056 | – |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/nrf5340.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | – | 31–50 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/nrf5340.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 71–72 | – | 130–154 | – |
| [reference free list, interrupts off (ours)](../../records/pools/nrf5340/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 13 | – | 41–60 | – |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | – | 50 | – |

</details>

</details>

<details id="raspberry-pi-pico-2-h" markdown="1">
<summary><strong>Raspberry Pi Pico 2 H</strong>, 150 MHz, method version 3: 15 configurations and a row of ours, <code>pair</code> alloc 10–76 cycles with the cache on</summary>

Raspberry Pi Pico 2 H (RP2350A, core 0, Cortex-M33), 150 MHz. Method version 3, at 150 MHz, with the board's option registers in every record.

<div class="onectx"><strong>Use from interrupts was tested</strong> in a series of its own, the concurrency series: an interrupt at every cycle of a call, on every board, with controls that must be caught (<a href="method-pools.html#use-from-interrupts">method</a>). What it observed is in each board's fold-out "Use from interrupts"; a library used in a way it does not document is never called failing. The numbers in the tables are of one context.</div>

Pattern `pair`: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call, and of the one call of init: the range over the eight placements, first pass. Flash: code and constants; RAM: beyond the blocks and their canaries.

| Configuration · pin | Tools | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | alloc, cache on | free, cache on | alloc, cache off | free, cache off | Documented use from interrupts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) · 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | tools v1.19.0 | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 560 | 4 | 1145–1192 | 1958–1960 | 41–42 | 35–37 | 954 | 803 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) · v2.1.0, 497b465 | tools v1.19.0 | ALLOC_LOCK_NONE, the library's default without threads | 336 | 45 | 785–840 | 1825–1896 | 59–60 | 52–53 | 1615–1616 | 1629–1632 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) · v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | tools v1.19.0 | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 288 | 24 | 1191–1316 | 7844–7913 | 33 | 51–52 | 1190–1191 | 1503–1572 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) · release/v5.2, 4ccd1a3 | tools v1.20.0 | none (cooperative processes) | 232 | 44 | 1787–1836 | 17155–17225 | 28 | 35 | 791–792 | 1012–1081 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) · 20.49.0, 7d604f2 (the ring buffers' pin) | tools v1.20.0 | none (the header documents none) | 176 | 25 | 615–848 | 1715–1787 | 34 | 15 | 865–866 | 549–551 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] · e1b4a3f (the ring buffers' pin, version 0.9.4) | tools v1.21.1 | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ | 262 | 132 | 1691–1807 | 11369–11371 | 23 | 28–29 | 614 | 803 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) · STABLE-2_2_1_RELEASE, 77dcd25 | tools v1.19.0 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 236 | 20 | 1373–1423 | 8202–8271 | 39 | 46–47 | 1287–1288 | 1437–1438 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) · main 5073178 (unreleased; after v0.1.0) | tools v1.19.0 | none on the boards; std::mutex on the host | 124 | 5 | 1769–1770 | 21885–21955 | 12 | 11 | 547 | 547–549 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] · 8ae5a2c (no release; "v0.1.0" in its commit message) | tools v1.21.13 | none: one context | 200 | 36 | 1007–1065 | 7558–7629 | 24 | 36–37 | 682 | 817 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 392 | 136 | 1897–1968 | 22814–22955 | 75–76 | 198 | 2087–2226 | 6857–6858 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 388 | 136 | 1849–1969 | 23460–23598 | 72 | 197 | 2175 | 6857–6858 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 384 | 136 | 1897–1968 | 22815–22955 | 74–75 | 198 | 2060–2199 | 6857–6858 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 312 | 136 | 1899–1969 | 23459–23598 | 38–39 | 197 | 1339–1408 | 6857–6858 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) · 9c9a6ab (the ring buffers' pin) | tools v1.20.0 | none | 128 | 8 | 2663–2768 | 36340–36409 | 10–11 | 42 | 493–494 | 1410–1412 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) · v6.5.2.202603b_rel, b2868c3 | tools v1.21.7 | interrupts off (TX_DISABLE), the release's port for each core | 732 | 192 | 4316–4419 | 11443–11649 | 49 | 34–35 | 1093–1094 | 970 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 846–957 | 7793–7864 | 15–16 | 13 | 574–576 | 574–576 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | none | – | – | 1069 | 7790 | 11 | 10 | 493 | 520 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

The same numbers with your own weights: the [comparison page for this board](compare-pools.html#board=pico2&scen=pair).

<details id="raspberry-pi-pico-2-h-use-from-interrupts" markdown="1">
<summary>Use from interrupts on this board (the concurrency series)</summary>

**Use from interrupts.** What the concurrency series observed with an interrupt at every cycle of the main context's alloc or free, cache off and on, in the classes of its method: within the library's documentation (passed, or a finding), ours, outside the library's documentation (only what was observed), and our controls, which must be caught. The longest wait of an interrupt is shown where the configuration takes interrupts off as built. Not part of any score. A library is tested only in the use its documentation covers: where it documents no use from interrupts, the cell is “not applicable”.

On this board with the cache off, a call longer than about 2,900 cycles is interrupted only in its first part: the sweep moves the interrupt up to 4,096 cycles after it is armed, and about 1,200 of those come before the call. The record's coverage per function names the instructions no interrupt landed on.

built here with ALLOC_LOCK_CMSIS_RTOS2 against CMSIS 6 headers (af1b110), no kernel linked, -D__PROGRAM_START=_start as CMSIS sets for picolibc (the project's own build of this option uses CMSIS 5 headers and -D__PROGRAM_START=1); the option's code only saves PRIMASK and masks interrupts (the concurrency series, bundle 301)

C_Allocator has two rows: the build the one-context numbers come from (no lock, the library's default on a bare-metal toolchain) and a build of its own with its lock option ALLOC_LOCK_CMSIS_RTOS2, which is not timed in one context.

memx has two rows: as it is (no lock; an interrupt handler and the main loop sharing it are outside its documentation) and with the protection its documentation asks for (interrupts off, in our adapter).

pool-allocator has two rows: as it is (no lock; two writers are outside its documentation) and with the exclusion its documentation asks of the caller for two writers (an interrupt mask, in our adapter).

| Configuration | Tools | Documented use from interrupts | Observed in the concurrency series | Trials | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) | [<span class="v-ok">passed</span>: nothing observed in 472892 trials](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-isr-2026-12-13/rp2350.json) (2026-12-13, tools v1.18.1) | 472892 | 50 of 164 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) | not applicable | – | – |
| [C_Allocator fb_allocator, ALLOC_LOCK_CMSIS_RTOS2 (C)](../../records/pools-isr/b301/rp2350/adapter_c_allocator_lock.json); a build of its own, not timed above | tools v1.19.0 | ALLOC_LOCK_CMSIS_RTOS2  Cortex-M PRIMASK interrupt masking (CMSIS-Core), for any CMSIS-RTOS2 kernel (RTX5, FreeRTOS, ...). ... With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc()/ALLOC_Free() may also be called from an interrupt. (source: src/LockGuard.h:20-21, :30-32 at 497b465) | [<span class="v-ok">passed</span>: nothing observed in 716136 trials; an interrupt waited at most 682 cycles with the cache off, 28 with it on](../../records/pools-isr/b301/rp2350/adapter_c_allocator_lock.json) | 716136 | 42 of 129 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) | [<span class="v-ok">passed</span>: nothing observed in 605152 trials](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-isr-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | 605152 | 52 of 111 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] | tools v1.21.1 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) | [<span class="v-ok">passed</span>: nothing observed in 422280 trials](../../records/pools-isr/rp2350/adapter_heapless.json) | 422280 | 35 of 91 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) | [<span class="v-ok">passed</span>: nothing observed in 626024 trials; an interrupt waited at most 478 cycles with the cache off, 21 with it on](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-isr-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | 626024 | 24 of 88 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) | not applicable | – | – |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | not applicable | – | – |
| [memx, interrupts off (C)](../../records/pools-isr/rp2350/adapter_memx_lock.json); a build of its own, not timed above | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | [<span class="v-ok">passed</span>: nothing observed in 496680 trials; an interrupt waited at most 597 cycles with the cache off, 39 with it on](../../records/pools-isr/rp2350/adapter_memx_lock.json) | 496680 | 9 of 87 |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear, interrupts off (C)](../../records/pools-isr/rp2350/adapter_aajll_lock.json); a build of its own, not timed above | tools v1.21.13 | "Two writers could both read the same flag as free and both claim the slot, so writers that share a pool need the caller's own exclusion, such as a mutex or a masked interrupt." (source: docs/design.md:51 at 54d9610) | [<span class="v-ok">passed</span>: nothing observed in 1027542 trials; an interrupt waited at most 10945 cycles with the cache off, 478 with it on](../../records/pools-isr/rp2350/adapter_aajll_lock.json) | 1027542 | 40 of 136 |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) | [<span class="v-ok">passed</span>: nothing observed in 542468 trials; an interrupt waited at most 380 cycles with the cache off, 20 with it on](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-isr-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | 542468 | 31 of 275 |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) | [<span class="v-ok">passed</span>: nothing observed in 420684 trials; an interrupt waited at most 395 cycles with the cache off, 15 with it on](../../records/pools-isr/rp2350/adapter_ref_primask.json) | 420684 | 6 of 42 |
| reference free list (ours; the baseline, timed in the same images; not a library); the control without a lock | tools v1.2 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) | [<span class="v-ok">caught</span> in 12740 of 412096 trials](../../records/pools-isr/rp2350/adapter_ref.json) | 412096 | 13 of 36 |
| broken: interrupts on too early in alloc (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 17272 of 420440 trials; an interrupt waited at most 313 cycles with the cache off, 13 with it on](../../records/pools-isr/rp2350/adapter_broken_isr_alloc.json) | 420440 | 8 of 37 |
| broken: interrupts on too early in free (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 16920 of 421020 trials; an interrupt waited at most 395 cycles with the cache off, 15 with it on](../../records/pools-isr/rp2350/adapter_broken_isr_free.json) | 421020 | 7 of 37 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="raspberry-pi-pico-2-h-every-pattern" markdown="1">
<summary>Every pattern on this board: bytes and init, and <code>pair</code>, <code>pair_full</code>, <code>fill_drain_lifo</code>, <code>fill_drain_fifo</code>, <code>mixed</code>, <code>empty</code></summary>

**Bytes and init.** Flash: the library's and the adapter's code and constants at `-O2`, measured in the board's images; RAM: beyond the 32 blocks of 32 bytes and the canaries. Init: cycles of one call that creates the pool in the adapter's storage, the range over the eight placements, first pass.

| Configuration | Tools | Library | Pin | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | Documented use from interrupts |
|---|---|---|---|---|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | embassy-rs/atomic-pool | 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 560 | 4 | 1145–1192 | 1958–1960 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | endurodave/C_Allocator | v2.1.0, 497b465 | ALLOC_LOCK_NONE, the library's default without threads | 336 | 45 | 785–840 | 1825–1896 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | CMSIS-RTX | v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 288 | 24 | 1191–1316 | 7844–7913 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | Contiki-NG | release/v5.2, 4ccd1a3 | none (cooperative processes) | 232 | 44 | 1787–1836 | 17155–17225 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | ETL | 20.49.0, 7d604f2 (the ring buffers' pin) | none (the header documents none) | 176 | 25 | 615–848 | 1715–1787 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] | tools v1.21.1 | heapless | e1b4a3f (the ring buffers' pin, version 0.9.4) | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ | 262 | 132 | 1691–1807 | 11369–11371 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | lwIP | STABLE-2_2_1_RELEASE, 77dcd25 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 236 | 20 | 1373–1423 | 8202–8271 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | bertmelis/MemoryPool | main 5073178 (unreleased; after v0.1.0) | none on the boards; std::mutex on the host | 124 | 5 | 1769–1770 | 21885–21955 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] | tools v1.21.13 | Luhaosong001/memx | 8ae5a2c (no release; "v0.1.0" in its commit message) | none: one context | 200 | 36 | 1007–1065 | 7558–7629 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 392 | 136 | 1897–1968 | 22814–22955 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 388 | 136 | 1849–1969 | 23460–23598 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 384 | 136 | 1897–1968 | 22815–22955 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 312 | 136 | 1899–1969 | 23459–23598 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | RIOT | 9c9a6ab (the ring buffers' pin) | none | 128 | 8 | 2663–2768 | 36340–36409 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | Eclipse ThreadX | v6.5.2.202603b_rel, b2868c3 | interrupts off (TX_DISABLE), the release's port for each core | 732 | 192 | 4316–4419 | 11443–11649 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | – | – | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 846–957 | 7793–7864 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | – | – | none | – | – | 1069 | 7790 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

**`pair`**: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 41–42 | 35–37 | 954 | 803 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 59–60 | 52–53 | 1615–1616 | 1629–1632 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 33 | 51–52 | 1190–1191 | 1503–1572 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 28 | 35 | 791–792 | 1012–1081 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 34 | 15 | 865–866 | 549–551 |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] | tools v1.21.1 | 23 | 28–29 | 614 | 803 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 39 | 46–47 | 1287–1288 | 1437–1438 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 12 | 11 | 547 | 547–549 |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] | tools v1.21.13 | 24 | 36–37 | 682 | 817 |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] | tools v1.21.13 | 75–76 | 198 | 2087–2226 | 6857–6858 |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 72 | 197 | 2175 | 6857–6858 |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] | tools v1.21.13 | 74–75 | 198 | 2060–2199 | 6857–6858 |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] | tools v1.21.13 | 38–39 | 197 | 1339–1408 | 6857–6858 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10–11 | 42 | 493–494 | 1410–1412 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 49 | 34–35 | 1093–1094 | 970 |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 15–16 | 13 | 574–576 | 574–576 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 11 | 10 | 493 | 520 |

**`pair_full`**: the same with 31 of the 32 blocks held. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 39 | 33 | 954 | 803 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 53 | 49–50 | 1615–1616 | 1629–1632 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 31 | 49 | 1190–1191 | 1503–1572 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 274 | 250 | 7146–7147 | 7367–7436 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 29 | 14 | 860–861 | 549–551 |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] | tools v1.21.1 | 22 | 27 | 614 | 803 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 36 | 44–45 | 1287–1288 | 1437–1438 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 547 | 547–549 |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] | tools v1.21.13 | 22 | 37 | 682 | 817 |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] | tools v1.21.13 | 501–502 | 194 | 11752–11891 | 6857–6858 |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 436 | 193 | 11840 | 6857–6858 |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] | tools v1.21.13 | 502 | 194 | 11763–11902 | 6857–6858 |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] | tools v1.21.13 | 345 | 193 | 9368–9437 | 6857–6858 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 41 | 493–494 | 1410–1412 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 46 | 32 | 1093–1094 | 970 |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 574–576 | 574–576 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 493 | 520 |

**`fill_drain_lifo`**: 8 times: 32 allocs, then 32 frees in reverse order. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 39 | 33 | 954 | 803 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 53 | 49–50 | 1614–1615 | 1629–1632 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 31 | 49 | 1190–1191 | 1503–1572 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 150 | 142 | 3968–3970 | 4190–4258 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 30 | 14 | 860–861 | 549–551 |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] | tools v1.21.1 | 22 | 27 | 614 | 803 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 36 | 44–45 | 1287–1288 | 1437–1438 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 547 | 547–549 |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] | tools v1.21.13 | 22 | 36 | 682 | 817 |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] | tools v1.21.13 | 69 | 194 | 2087–2226 | 6857–6858 |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 65 | 193 | 2175 | 6857–6858 |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] | tools v1.21.13 | 285 | 194 | 6912–7050 | 6857–6858 |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] | tools v1.21.13 | 190 | 193 | 5354–5422 | 6857–6858 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 41 | 493–494 | 1410–1412 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 46 | 32 | 1093–1094 | 970 |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 574–576 | 574–576 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 493 | 520 |

**`fill_drain_fifo`**: 8 times: 32 allocs, then 32 frees in the order of the allocs. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 39 | 33–35 | 954 | 803 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 53 | 49–50 | 1614–1615 | 1629–1632 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 31 | 49–51 | 1190–1191 | 1503–1572 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 150 | 142 | 3968–3970 | 4190–4258 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 30 | 14 | 860–861 | 549–551 |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] | tools v1.21.1 | 22 | 27 | 614 | 803 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 36 | 44–45 | 1287–1288 | 1437–1438 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 547 | 547–549 |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] | tools v1.21.13 | 22 | 36 | 682 | 817 |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] | tools v1.21.13 | 69 | 194 | 2087–2226 | 6857–6858 |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 65 | 193 | 2175 | 6857–6858 |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] | tools v1.21.13 | 285 | 194 | 6912–7050 | 6857–6858 |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] | tools v1.21.13 | 190 | 193 | 5354–5422 | 6857–6858 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 41 | 493–494 | 1410–1412 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 46 | 32 | 1093–1094 | 970 |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 574–576 | 574–576 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 493 | 520 |

**`mixed`**: 512 calls from a fixed seed, the pool between 25 % and 75 % full. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 39–41 | 33 | 954 | 803 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 53–56 | 49–50 | 1614–1615 | 1629–1632 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 31–32 | 49 | 1190–1191 | 1503–1572 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 101–103 | 98 | 2718–2719 | 2926–2995 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 30 | 14 | 860–861 | 549–551 |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] | tools v1.21.1 | 22–23 | 27–28 | 614 | 803 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 36 | 44–45 | 1287–1288 | 1437–1438 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 547 | 547–549 |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] | tools v1.21.13 | 22 | 36 | 682 | 817 |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] | tools v1.21.13 | 74 | 194 | 2188–2327 | 6857–6858 |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 69 | 193 | 2276 | 6857–6858 |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] | tools v1.21.13 | 200 | 194 | 5003–5142 | 6857–6858 |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] | tools v1.21.13 | 129 | 193 | 3774–3843 | 6857–6858 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | 41 | 493–494 | 1410–1412 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 46–48 | 32 | 1093–1094 | 970 |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 14 | 12 | 574–576 | 574–576 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | 9 | 493 | 520 |

**`empty`**: 256 allocs on an exhausted pool, each of which must fail; no free. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/rp2350.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 29 | – | 792 | – |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/rp2350.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 62–64 | – | 2538–2539 | – |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/rp2350.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 21–22 | – | 931–932 | – |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/rp2350.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 276 | – | 7340–7341 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/rp2350.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 13 | – | 644–645 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/rp2350/adapter_heapless.json)[5] | tools v1.21.1 | 20 | – | 684 | – |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/rp2350.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 32 | – | 1330–1331 | – |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/rp2350.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 10 | – | 617 | – |
| [memx (C)](../../records/pools/rp2350/adapter_memx.json)[8] | tools v1.21.13 | 16 | – | 698 | – |
| [pool-allocator, hash (C)](../../records/pools/rp2350/adapter_aajll_hash.json)[9] | tools v1.21.13 | 484 | – | 11275 | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/rp2350/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 420 | – | 11373–11374 | – |
| [pool-allocator, linear (C)](../../records/pools/rp2350/adapter_aajll.json)[11] | tools v1.21.13 | 483 | – | 11248 | – |
| [pool-allocator, linear, volatile (C)](../../records/pools/rp2350/adapter_aajll_vol.json)[12] | tools v1.21.13 | 333 | – | 8987–9056 | – |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/rp2350.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 10 | – | 590–591 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/rp2350.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 44 | – | 1314–1315 | – |
| [reference free list, interrupts off (ours)](../../records/pools/rp2350/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 13 | – | 671–673 | – |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 10 | – | 590 | – |

</details>

</details>

<details id="nucleo-g474re" markdown="1">
<summary><strong>NUCLEO-G474RE</strong>, 170 MHz, method version 3: 15 configurations and a row of ours, <code>pair</code> alloc 13–147 cycles with the cache on</summary>

NUCLEO-G474RE (STM32G474RET6, Cortex-M4F), 170 MHz. Method version 3, at 170 MHz, with the board's option registers in every record.

<div class="onectx"><strong>Use from interrupts was tested</strong> in a series of its own, the concurrency series: an interrupt at every cycle of a call, on every board, with controls that must be caught (<a href="method-pools.html#use-from-interrupts">method</a>). What it observed is in each board's fold-out "Use from interrupts"; a library used in a way it does not document is never called failing. The numbers in the tables are of one context.</div>

Pattern `pair`: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call, and of the one call of init: the range over the eight placements, first pass. Flash: code and constants; RAM: beyond the blocks and their canaries.

| Configuration · pin | Tools | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | alloc, cache on | free, cache on | alloc, cache off | free, cache off | Documented use from interrupts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) · 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | tools v1.19.0 | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 604 | 4 | 141 | 152–156 | 50–72 | 43–62 | 97–98 | 81–82 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] · v2.1.0, 497b465 | tools v1.19.0 | ALLOC_LOCK_NONE, the library's default without threads | 336 | 45 | 113–118 | 121–122 | 75–90 | 72–82 | 121–125 | 111–117 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) · v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | tools v1.19.0 | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 288 | 24 | 305–307 | 650–675 | 41–49 | 68–72 | 72–91 | 105–127 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] · release/v5.2, 4ccd1a3 | tools v1.20.0 | none (cooperative processes) | 232 | 44 | 969–975 | 1491–1492 | 38–46 | 46–50 | 64–67 | 79–82 | – |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] · 20.49.0, 7d604f2 (the ring buffers' pin) | tools v1.20.0 | none (the header documents none) | 172 | 25 | 84–90 | 114–121 | 42–46 | 18–22 | 63–68 | 34–39 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] · e1b4a3f (the ring buffers' pin, version 0.9.4) | tools v1.21.1 | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ | 262 | 132 | 543–550 | 1070–1136 | 29 | 36 | 48–52 | 69 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) · STABLE-2_2_1_RELEASE, 77dcd25 | tools v1.19.0 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 236 | 20 | 373–383 | 667–827 | 44–52 | 57–61 | 96–97 | 104–114 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) · main 5073178 (unreleased; after v0.1.0) | tools v1.19.0 | none on the boards; std::mutex on the host | 120 | 5 | 1039–1050 | 1741–1833 | 13–17 | 13–17 | 32–34 | 30–33 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] · 8ae5a2c (no release; "v0.1.0" in its commit message) | tools v1.21.13 | none: one context | 196 | 36 | 395–399 | 679–763 | 29 | 47 | 51–52 | 63–70 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 432 | 136 | 1153–1154 | 2072–2139 | 128–147 | 198–213 | 169–178 | 441–603 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 388 | 136 | 1119–1122 | 1949–1998 | 97–101 | 212–217 | 156–159 | 499–593 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 424 | 136 | 1153–1154 | 2072–2139 | 92–134 | 189–209 | 163–172 | 441–603 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 308 | 136 | 1123–1126 | 1949–1998 | 56–60 | 212–217 | 92–95 | 499–593 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] · 9c9a6ab (the ring buffers' pin) | tools v1.20.0 | none | 128 | 8 | 1233–1238 | 2954–3237 | 17 | 54 | 28–33 | 106–110 | – |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] · v6.5.2.202603b_rel, b2868c3 | tools v1.21.7 | interrupts off (TX_DISABLE), the release's port for each core | 724 | 192 | 720–723 | 935–978 | 64–68 | 50 | 89–98 | 83–87 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | PRIMASK around each call: a row of ours, not a library | 116 | 12 | 270–276 | 584–621 | 17–21 | 16–20 | 34–38 | 34–36 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | none | – | – | 270 | 584 | 17 | 17 | 33 | 31 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

The same numbers with your own weights: the [comparison page for this board](compare-pools.html#board=nucleo-g474re&scen=pair).

<details id="nucleo-g474re-use-from-interrupts" markdown="1">
<summary>Use from interrupts on this board (the concurrency series)</summary>

**Use from interrupts.** What the concurrency series observed with an interrupt at every cycle of the main context's alloc or free, cache off and on, in the classes of its method: within the library's documentation (passed, or a finding), ours, outside the library's documentation (only what was observed), and our controls, which must be caught. The longest wait of an interrupt is shown where the configuration takes interrupts off as built. Not part of any score. A library is tested only in the use its documentation covers: where it documents no use from interrupts, the cell is “not applicable”.

built here with ALLOC_LOCK_CMSIS_RTOS2 against CMSIS 6 headers (af1b110), no kernel linked, -D__PROGRAM_START=_start as CMSIS sets for picolibc (the project's own build of this option uses CMSIS 5 headers and -D__PROGRAM_START=1); the option's code only saves PRIMASK and masks interrupts (the concurrency series, bundle 301)

C_Allocator has two rows: the build the one-context numbers come from (no lock, the library's default on a bare-metal toolchain) and a build of its own with its lock option ALLOC_LOCK_CMSIS_RTOS2, which is not timed in one context.

memx has two rows: as it is (no lock; an interrupt handler and the main loop sharing it are outside its documentation) and with the protection its documentation asks for (interrupts off, in our adapter).

pool-allocator has two rows: as it is (no lock; two writers are outside its documentation) and with the exclusion its documentation asks of the caller for two writers (an interrupt mask, in our adapter).

| Configuration | Tools | Documented use from interrupts | Observed in the concurrency series | Trials | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) | [<span class="v-ok">passed</span>: nothing observed in 68156 trials](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-isr-2026-12-13/stm32g474.json) (2026-12-13, tools v1.18.1) | 68156 | 56 of 175 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] | tools v1.19.0 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) | not applicable | – | – |
| [C_Allocator fb_allocator, ALLOC_LOCK_CMSIS_RTOS2 (C)](../../records/pools-isr/b301/stm32g474/adapter_c_allocator_lock.json); a build of its own, not timed above | tools v1.19.0 | ALLOC_LOCK_CMSIS_RTOS2  Cortex-M PRIMASK interrupt masking (CMSIS-Core), for any CMSIS-RTOS2 kernel (RTX5, FreeRTOS, ...). ... With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc()/ALLOC_Free() may also be called from an interrupt. (source: src/LockGuard.h:20-21, :30-32 at 497b465) | [<span class="v-ok">passed</span>: nothing observed in 86652 trials; an interrupt waited at most 53 cycles with the cache off, 27 with it on](../../records/pools-isr/b301/stm32g474/adapter_c_allocator_lock.json) | 86652 | 41 of 129 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) | tools v1.19.0 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) | [<span class="v-ok">passed</span>: nothing observed in 73088 trials](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-isr-2026-12-13/stm32g474.json) (2026-12-13, tools v1.19.0) | 73088 | 54 of 110 |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] | tools v1.20.0 | – | not applicable | – | – |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] | tools v1.20.0 | – | not applicable | – | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] | tools v1.21.1 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) | [<span class="v-ok">passed</span>: nothing observed in 57528 trials](../../records/pools-isr/stm32g474/adapter_heapless.json) | 57528 | 36 of 91 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) | [<span class="v-ok">passed</span>: nothing observed in 74236 trials; an interrupt waited at most 35 cycles with the cache off, 18 with it on](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-isr-2026-12-13/stm32g474.json) (2026-12-13, tools v1.19.0) | 74236 | 24 of 88 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) | not applicable | – | – |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | not applicable | – | – |
| [memx, interrupts off (C)](../../records/pools-isr/stm32g474/adapter_memx_lock.json); a build of its own, not timed above | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | [<span class="v-ok">passed</span>: nothing observed in 62210 trials; an interrupt waited at most 53 cycles with the cache off, 50 with it on](../../records/pools-isr/stm32g474/adapter_memx_lock.json) | 62210 | 8 of 83 |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear, interrupts off (C)](../../records/pools-isr/stm32g474/adapter_aajll_lock.json); a build of its own, not timed above | tools v1.21.13 | "Two writers could both read the same flag as free and both claim the slot, so writers that share a pool need the caller's own exclusion, such as a mutex or a masked interrupt." (source: docs/design.md:51 at 54d9610) | [<span class="v-ok">passed</span>: nothing observed in 229634 trials; an interrupt waited at most 1207 cycles with the cache off, 472 with it on](../../records/pools-isr/stm32g474/adapter_aajll_lock.json) | 229634 | 41 of 143 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] | tools v1.20.0 | – | not applicable | – | – |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] | tools v1.21.7 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) | [<span class="v-ok">passed</span>: nothing observed in 73272 trials; an interrupt waited at most 30 cycles with the cache off, 29 with it on](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-isr-2026-12-13/stm32g474.json) (2026-12-13, tools v1.19.0) | 73272 | 30 of 276 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) | [<span class="v-ok">passed</span>: nothing observed in 48904 trials; an interrupt waited at most 17 cycles with the cache off, 12 with it on](../../records/pools-isr/stm32g474/adapter_ref_primask.json) | 48904 | 5 of 40 |
| reference free list (ours; the baseline, timed in the same images; not a library); the control without a lock | tools v1.2 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) | [<span class="v-ok">caught</span> in 900 of 46644 trials](../../records/pools-isr/stm32g474/adapter_ref.json) | 46644 | 12 of 34 |
| broken: interrupts on too early in alloc (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 1496 of 49076 trials; an interrupt waited at most 16 cycles with the cache off, 12 with it on](../../records/pools-isr/stm32g474/adapter_broken_isr_alloc.json) | 49076 | 7 of 37 |
| broken: interrupts on too early in free (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 1456 of 49524 trials; an interrupt waited at most 18 cycles with the cache off, 12 with it on](../../records/pools-isr/stm32g474/adapter_broken_isr_free.json) | 49524 | 7 of 37 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-g474re-every-pattern" markdown="1">
<summary>Every pattern on this board: bytes and init, and <code>pair</code>, <code>pair_full</code>, <code>fill_drain_lifo</code>, <code>fill_drain_fifo</code>, <code>mixed</code>, <code>empty</code></summary>

**Bytes and init.** Flash: the library's and the adapter's code and constants at `-O2`, measured in the board's images; RAM: beyond the 32 blocks of 32 bytes and the canaries. Init: cycles of one call that creates the pool in the adapter's storage, the range over the eight placements, first pass.

| Configuration | Tools | Library | Pin | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | Documented use from interrupts |
|---|---|---|---|---|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | embassy-rs/atomic-pool | 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 604 | 4 | 141 | 152–156 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] | tools v1.19.0 | endurodave/C_Allocator | v2.1.0, 497b465 | ALLOC_LOCK_NONE, the library's default without threads | 336 | 45 | 113–118 | 121–122 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) | tools v1.19.0 | CMSIS-RTX | v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 288 | 24 | 305–307 | 650–675 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] | tools v1.20.0 | Contiki-NG | release/v5.2, 4ccd1a3 | none (cooperative processes) | 232 | 44 | 969–975 | 1491–1492 | – |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] | tools v1.20.0 | ETL | 20.49.0, 7d604f2 (the ring buffers' pin) | none (the header documents none) | 172 | 25 | 84–90 | 114–121 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] | tools v1.21.1 | heapless | e1b4a3f (the ring buffers' pin, version 0.9.4) | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ | 262 | 132 | 543–550 | 1070–1136 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | lwIP | STABLE-2_2_1_RELEASE, 77dcd25 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 236 | 20 | 373–383 | 667–827 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | bertmelis/MemoryPool | main 5073178 (unreleased; after v0.1.0) | none on the boards; std::mutex on the host | 120 | 5 | 1039–1050 | 1741–1833 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] | tools v1.21.13 | Luhaosong001/memx | 8ae5a2c (no release; "v0.1.0" in its commit message) | none: one context | 196 | 36 | 395–399 | 679–763 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 432 | 136 | 1153–1154 | 2072–2139 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 388 | 136 | 1119–1122 | 1949–1998 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 424 | 136 | 1153–1154 | 2072–2139 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 308 | 136 | 1123–1126 | 1949–1998 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] | tools v1.20.0 | RIOT | 9c9a6ab (the ring buffers' pin) | none | 128 | 8 | 1233–1238 | 2954–3237 | – |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] | tools v1.21.7 | Eclipse ThreadX | v6.5.2.202603b_rel, b2868c3 | interrupts off (TX_DISABLE), the release's port for each core | 724 | 192 | 720–723 | 935–978 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | – | – | PRIMASK around each call: a row of ours, not a library | 116 | 12 | 270–276 | 584–621 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | – | – | none | – | – | 270 | 584 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

**`pair`**: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 50–72 | 43–62 | 97–98 | 81–82 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] | tools v1.19.0 | 75–90 | 72–82 | 121–125 | 111–117 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) | tools v1.19.0 | 41–49 | 68–72 | 72–91 | 105–127 |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] | tools v1.20.0 | 38–46 | 46–50 | 64–67 | 79–82 |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] | tools v1.20.0 | 42–46 | 18–22 | 63–68 | 34–39 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] | tools v1.21.1 | 29 | 36 | 48–52 | 69 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 44–52 | 57–61 | 96–97 | 104–114 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 13–17 | 13–17 | 32–34 | 30–33 |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] | tools v1.21.13 | 29 | 47 | 51–52 | 63–70 |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] | tools v1.21.13 | 128–147 | 198–213 | 169–178 | 441–603 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 97–101 | 212–217 | 156–159 | 499–593 |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] | tools v1.21.13 | 92–134 | 189–209 | 163–172 | 441–603 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] | tools v1.21.13 | 56–60 | 212–217 | 92–95 | 499–593 |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] | tools v1.20.0 | 17 | 54 | 28–33 | 106–110 |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] | tools v1.21.7 | 64–68 | 50 | 89–98 | 83–87 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 17–21 | 16–20 | 34–38 | 34–36 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 17 | 17 | 33 | 31 |

**`pair_full`**: the same with 31 of the 32 blocks held. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 50–72 | 43–62 | 97–98 | 81–82 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] | tools v1.19.0 | 75–90 | 72–82 | 121–125 | 111–117 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) | tools v1.19.0 | 41–49 | 68–72 | 72–91 | 105–127 |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] | tools v1.20.0 | 348–356 | 325–329 | 591–811 | 606–764 |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] | tools v1.20.0 | 41–45 | 18–22 | 62–66 | 34–39 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] | tools v1.21.1 | 29 | 36 | 48–52 | 69 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 44–52 | 57–61 | 96–97 | 104–114 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 13–17 | 13–17 | 32–34 | 30–33 |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] | tools v1.21.13 | 29 | 51 | 51–52 | 65–72 |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] | tools v1.21.13 | 551–607 | 198–213 | 1250–1290 | 441–603 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 498–502 | 212–217 | 1054–1144 | 499–593 |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] | tools v1.21.13 | 526–600 | 185–209 | 1248–1288 | 441–603 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] | tools v1.21.13 | 428–432 | 212–217 | 805–1025 | 499–593 |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] | tools v1.20.0 | 17 | 54 | 28–33 | 106–110 |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] | tools v1.21.7 | 64–68 | 50 | 89–98 | 83–87 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 17–21 | 16–20 | 34–38 | 34–36 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 17 | 17 | 33 | 31 |

**`fill_drain_lifo`**: 8 times: 32 allocs, then 32 frees in reverse order. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 50–51 | 43–44 | 97–98 | 81–82 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] | tools v1.19.0 | 67–68 | 64–65 | 121–125 | 111–117 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) | tools v1.19.0 | 41 | 68 | 72–91 | 105–127 |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] | tools v1.20.0 | 193 | 186 | 328–439 | 342–423 |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] | tools v1.20.0 | 41 | 18 | 62–66 | 34–39 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] | tools v1.21.1 | 29 | 36 | 48–52 | 69 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 44 | 57 | 96–97 | 104–114 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 13 | 13 | 32–34 | 30–33 |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] | tools v1.21.13 | 25 | 47 | 51–52 | 64–71 |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] | tools v1.21.13 | 90–91 | 178 | 169–178 | 441–603 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 89–90 | 205–206 | 156–159 | 499–593 |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] | tools v1.21.13 | 302–303 | 178 | 706–730 | 441–603 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] | tools v1.21.13 | 234 | 204–205 | 448–560 | 499–593 |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] | tools v1.20.0 | 13 | 50 | 28–33 | 106–110 |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] | tools v1.21.7 | 64 | 50 | 89–98 | 83–87 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 17 | 16 | 34–38 | 34–36 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 13 | 13 | 33 | 31 |

**`fill_drain_fifo`**: 8 times: 32 allocs, then 32 frees in the order of the allocs. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 51 | 43–44 | 97–98 | 81–82 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] | tools v1.19.0 | 68 | 65 | 121–125 | 111–117 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) | tools v1.19.0 | 41–42 | 68 | 72–91 | 105–127 |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] | tools v1.20.0 | 193 | 186 | 328–439 | 342–423 |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] | tools v1.20.0 | 41–42 | 18 | 62–66 | 34–39 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] | tools v1.21.1 | 29 | 36 | 48–52 | 69 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 44 | 57 | 96–97 | 104–114 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 13 | 13 | 32–34 | 30–33 |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] | tools v1.21.13 | 25–26 | 47 | 51–52 | 64–71 |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] | tools v1.21.13 | 91 | 178 | 169–178 | 441–603 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 90 | 205–206 | 156–159 | 499–593 |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] | tools v1.21.13 | 303 | 178 | 706–730 | 441–603 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] | tools v1.21.13 | 235 | 205–206 | 448–560 | 499–593 |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] | tools v1.20.0 | 13 | 50 | 28–33 | 106–110 |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] | tools v1.21.7 | 64–65 | 50–51 | 89–98 | 83–87 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 17 | 16 | 34–38 | 34–36 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 13 | 13 | 33 | 31 |

**`mixed`**: 512 calls from a fixed seed, the pool between 25 % and 75 % full. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 50–65 | 43–53 | 97–98 | 81–82 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] | tools v1.19.0 | 75–83 | 73–75 | 121–125 | 111–117 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) | tools v1.19.0 | 41–45 | 68–70 | 72–91 | 105–127 |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] | tools v1.20.0 | 132–136 | 130–132 | 224–293 | 238–287 |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] | tools v1.20.0 | 41–43 | 18–20 | 62–66 | 34–39 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] | tools v1.21.1 | 29 | 36 | 48–52 | 69 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 44–48 | 57–59 | 96–97 | 104–114 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 13–15 | 13–15 | 32–34 | 30–33 |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] | tools v1.21.13 | 27 | 48 | 51–52 | 64–71 |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] | tools v1.21.13 | 113–127 | 190–196 | 180–190 | 441–603 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 104–113 | 213–220 | 166–168 | 499–593 |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] | tools v1.21.13 | 237–245 | 190–196 | 492–510 | 441–603 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] | tools v1.21.13 | 165–167 | 208–211 | 308–377 | 499–593 |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] | tools v1.20.0 | 15 | 52 | 28–33 | 106–110 |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] | tools v1.21.7 | 64–68 | 50–60 | 89–98 | 83–87 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 17–19 | 16–18 | 34–38 | 34–36 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 15 | 13 | 33 | 31 |

**`empty`**: 256 allocs on an exhausted pool, each of which must fail; no free. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32g474.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 37 | – | 66–73 | – |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g474/adapter_c_allocator.json)[2] | tools v1.19.0 | 76 | – | 176 | – |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g474/adapter_cmsis_rtx.json) | tools v1.19.0 | 28 | – | 67 | – |
| [Contiki-NG memb (C)](../../records/pools/stm32g474/adapter_contiki.json)[3] | tools v1.20.0 | 348 | – | 601–822 | – |
| [ETL etl::pool (C++)](../../records/pools/stm32g474/adapter_etl.json)[4] | tools v1.20.0 | 15 | – | 39 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32g474/adapter_heapless.json)[5] | tools v1.21.1 | 28 | – | 52–57 | – |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32g474.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 41 | – | 95 | – |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32g474.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 13 | – | 30–33 | – |
| [memx (C)](../../records/pools/stm32g474/adapter_memx.json)[8] | tools v1.21.13 | 20 | – | 44–45 | – |
| [pool-allocator, hash (C)](../../records/pools/stm32g474/adapter_aajll_hash.json)[9] | tools v1.21.13 | 491 | – | 1210–1238 | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g474/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 467 | – | 1024–1127 | – |
| [pool-allocator, linear (C)](../../records/pools/stm32g474/adapter_aajll.json)[11] | tools v1.21.13 | 486 | – | 1204–1232 | – |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g474/adapter_aajll_vol.json)[12] | tools v1.21.13 | 403 | – | 781–1010 | – |
| [RIOT memarray (C)](../../records/pools/stm32g474/adapter_riot.json)[13] | tools v1.20.0 | 13 | – | 29–38 | – |
| [ThreadX block pool (C)](../../records/pools/stm32g474/adapter_threadx.json)[14] | tools v1.21.7 | 59 | – | 102–103 | – |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g474/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 17 | – | 35–39 | – |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 13 | – | 29 | – |

</details>

</details>

<details id="nucleo-h723zg" markdown="1">
<summary><strong>NUCLEO-H723ZG</strong>, 520 MHz, method version 3: 15 configurations and a row of ours, <code>pair</code> alloc 11–92 cycles with the cache on</summary>

NUCLEO-H723ZG (STM32H723ZGT6, Cortex-M7), 520 MHz. Method version 3, at 520 MHz, with the board's option registers in every record.

<div class="onectx"><strong>Use from interrupts was tested</strong> in a series of its own, the concurrency series: an interrupt at every cycle of a call, on every board, with controls that must be caught (<a href="method-pools.html#use-from-interrupts">method</a>). What it observed is in each board's fold-out "Use from interrupts"; a library used in a way it does not document is never called failing. The numbers in the tables are of one context.</div>

Pattern `pair`: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call, and of the one call of init: the range over the eight placements, first pass. Flash: code and constants; RAM: beyond the blocks and their canaries.

| Configuration · pin | Tools | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | alloc, cache on | free, cache on | alloc, cache off | free, cache off | Documented use from interrupts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) · 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | tools v1.19.0 | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 608 | 4 | 202–236 | 292–334 | 55–59 | 47–48 | 120–148 | 94–126 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) · v2.1.0, 497b465 | tools v1.19.0 | ALLOC_LOCK_NONE, the library's default without threads | 336 | 45 | 198–232 | 244–270 | 55–59 | 46–47 | 178–220 | 174–212 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) · v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | tools v1.19.0 | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 292 | 24 | 272–314 | 314–1208 | 36–38 | 51–62 | 88–140 | 128–178 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) · release/v5.2, 4ccd1a3 | tools v1.20.0 | none (cooperative processes) | 232 | 44 | 583–623 | 852–880 | 29–37 | 32–43 | 78–133 | 112–182 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) · 20.49.0, 7d604f2 (the ring buffers' pin) | tools v1.20.0 | none (the header documents none) | 172 | 25 | 121–160 | 212–250 | 25 | 15 | 68–94 | 52–64 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] · e1b4a3f (the ring buffers' pin, version 0.9.4) | tools v1.21.1 | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ | 262 | 132 | 534–578 | 674–1370 | 31–32 | 34–35 | 86–106 | 80–122 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) · STABLE-2_2_1_RELEASE, 77dcd25 | tools v1.19.0 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 236 | 20 | 298–344 | 384–1268 | 56–60 | 54–60 | 178–216 | 184–252 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) · main 5073178 (unreleased; after v0.1.0) | tools v1.19.0 | none on the boards; std::mutex on the host | 124 | 5 | 568–620 | 762–1574 | 11 | 10 | 44–64 | 38–56 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] · 8ae5a2c (no release; "v0.1.0" in its commit message) | tools v1.21.13 | none: one context | 200 | 36 | 230–278 | 318–1160 | 18–20 | 32–35 | 58–80 | 67–96 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 428 | 136 | 1055–1083 | 1264–1942 | 89–92 | 128–146 | 209–229 | 192–1080 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 384 | 136 | 622–670 | 820–1844 | 57–67 | 98–114 | 181–222 | 183–1062 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 424 | 136 | 1051–1083 | 1264–1942 | 82–91 | 128–146 | 207–233 | 192–1081 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 300 | 136 | 633–677 | 820–1844 | 37–40 | 98–99 | 119–133 | 178–1062 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) · 9c9a6ab (the ring buffers' pin) | tools v1.20.0 | none | 128 | 8 | 927–983 | 3688–4784 | 11–14 | 25–31 | 54–64 | 136–154 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) · v6.5.2.202603b_rel, b2868c3 | tools v1.21.7 | interrupts off (TX_DISABLE), the release's port for each core | 720 | 192 | 662–722 | 716–1580 | 48–50 | 47–49 | 122–152 | 120–164 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 219–275 | 294–1186 | 24 | 25 | 55–79 | 50–70 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | none | – | – | 225 | 1110 | 11 | 11 | 54 | 38 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

The same numbers with your own weights: the [comparison page for this board](compare-pools.html#board=nucleo-h723zg&scen=pair).

<details id="nucleo-h723zg-use-from-interrupts" markdown="1">
<summary>Use from interrupts on this board (the concurrency series)</summary>

**Use from interrupts.** What the concurrency series observed with an interrupt at every cycle of the main context's alloc or free, cache off and on, in the classes of its method: within the library's documentation (passed, or a finding), ours, outside the library's documentation (only what was observed), and our controls, which must be caught. The longest wait of an interrupt is shown where the configuration takes interrupts off as built. Not part of any score. A library is tested only in the use its documentation covers: where it documents no use from interrupts, the cell is “not applicable”.

built here with ALLOC_LOCK_CMSIS_RTOS2 against CMSIS 6 headers (af1b110), no kernel linked, -D__PROGRAM_START=_start as CMSIS sets for picolibc (the project's own build of this option uses CMSIS 5 headers and -D__PROGRAM_START=1); the option's code only saves PRIMASK and masks interrupts (the concurrency series, bundle 301)

C_Allocator has two rows: the build the one-context numbers come from (no lock, the library's default on a bare-metal toolchain) and a build of its own with its lock option ALLOC_LOCK_CMSIS_RTOS2, which is not timed in one context.

memx has two rows: as it is (no lock; an interrupt handler and the main loop sharing it are outside its documentation) and with the protection its documentation asks for (interrupts off, in our adapter).

pool-allocator has two rows: as it is (no lock; two writers are outside its documentation) and with the exclusion its documentation asks of the caller for two writers (an interrupt mask, in our adapter).

| Configuration | Tools | Documented use from interrupts | Observed in the concurrency series | Trials | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) | [<span class="v-ok">passed</span>: nothing observed in 79104 trials](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-isr-2026-12-13/stm32h723.json) (2026-12-13, tools v1.18.1) | 79104 | 45 of 177 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) | not applicable | – | – |
| [C_Allocator fb_allocator, ALLOC_LOCK_CMSIS_RTOS2 (C)](../../records/pools-isr/b301/stm32h723/adapter_c_allocator_lock.json); a build of its own, not timed above | tools v1.19.0 | ALLOC_LOCK_CMSIS_RTOS2  Cortex-M PRIMASK interrupt masking (CMSIS-Core), for any CMSIS-RTOS2 kernel (RTX5, FreeRTOS, ...). ... With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc()/ALLOC_Free() may also be called from an interrupt. (source: src/LockGuard.h:20-21, :30-32 at 497b465) | [<span class="v-ok">passed</span>: nothing observed in 115008 trials; an interrupt waited at most 109 cycles with the cache off, 44 with it on](../../records/pools-isr/b301/stm32h723/adapter_c_allocator_lock.json) | 115008 | 29 of 129 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) | [<span class="v-ok">passed</span>: nothing observed in 94062 trials](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-isr-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | 94062 | 47 of 111 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] | tools v1.21.1 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) | [<span class="v-ok">passed</span>: nothing observed in 73333 trials](../../records/pools-isr/stm32h723/adapter_heapless.json) | 73333 | 31 of 91 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) | [<span class="v-ok">passed</span>: nothing observed in 94516 trials; an interrupt waited at most 77 cycles with the cache off, 37 with it on](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-isr-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | 94516 | 19 of 88 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) | not applicable | – | – |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | not applicable | – | – |
| [memx, interrupts off (C)](../../records/pools-isr/stm32h723/adapter_memx_lock.json); a build of its own, not timed above | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | [<span class="v-ok">passed</span>: nothing observed in 73638 trials; an interrupt waited at most 63 cycles with the cache off, 44 with it on](../../records/pools-isr/stm32h723/adapter_memx_lock.json) | 73638 | 9 of 85 |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear, interrupts off (C)](../../records/pools-isr/stm32h723/adapter_aajll_lock.json); a build of its own, not timed above | tools v1.21.13 | "Two writers could both read the same flag as free and both claim the slot, so writers that share a pool need the caller's own exclusion, such as a mutex or a masked interrupt." (source: docs/design.md:51 at 54d9610) | [<span class="v-ok">passed</span>: nothing observed in 215174 trials; an interrupt waited at most 1172 cycles with the cache off, 623 with it on](../../records/pools-isr/stm32h723/adapter_aajll_lock.json) | 215174 | 35 of 147 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | – | not applicable | – | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) | [<span class="v-ok">passed</span>: nothing observed in 86024 trials; an interrupt waited at most 66 cycles with the cache off, 33 with it on](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-isr-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | 86024 | 32 of 277 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) | [<span class="v-ok">passed</span>: nothing observed in 67232 trials; an interrupt waited at most 67 cycles with the cache off, 27 with it on](../../records/pools-isr/stm32h723/adapter_ref_primask.json) | 67232 | 6 of 42 |
| reference free list (ours; the baseline, timed in the same images; not a library); the control without a lock | tools v1.2 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) | [<span class="v-ok">caught</span> in 452 of 61140 trials](../../records/pools-isr/stm32h723/adapter_ref.json) | 61140 | 11 of 36 |
| broken: interrupts on too early in alloc (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 3128 of 67068 trials; an interrupt waited at most 41 cycles with the cache off, 24 with it on](../../records/pools-isr/stm32h723/adapter_broken_isr_alloc.json) | 67068 | 8 of 37 |
| broken: interrupts on too early in free (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 1800 of 67968 trials; an interrupt waited at most 63 cycles with the cache off, 27 with it on](../../records/pools-isr/stm32h723/adapter_broken_isr_free.json) | 67968 | 8 of 37 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-h723zg-every-pattern" markdown="1">
<summary>Every pattern on this board: bytes and init, and <code>pair</code>, <code>pair_full</code>, <code>fill_drain_lifo</code>, <code>fill_drain_fifo</code>, <code>mixed</code>, <code>empty</code></summary>

**Bytes and init.** Flash: the library's and the adapter's code and constants at `-O2`, measured in the board's images; RAM: beyond the 32 blocks of 32 bytes and the canaries. Init: cycles of one call that creates the pool in the adapter's storage, the range over the eight placements, first pass.

| Configuration | Tools | Library | Pin | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | Documented use from interrupts |
|---|---|---|---|---|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | embassy-rs/atomic-pool | 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 608 | 4 | 202–236 | 292–334 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | endurodave/C_Allocator | v2.1.0, 497b465 | ALLOC_LOCK_NONE, the library's default without threads | 336 | 45 | 198–232 | 244–270 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | CMSIS-RTX | v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 292 | 24 | 272–314 | 314–1208 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | Contiki-NG | release/v5.2, 4ccd1a3 | none (cooperative processes) | 232 | 44 | 583–623 | 852–880 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | ETL | 20.49.0, 7d604f2 (the ring buffers' pin) | none (the header documents none) | 172 | 25 | 121–160 | 212–250 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] | tools v1.21.1 | heapless | e1b4a3f (the ring buffers' pin, version 0.9.4) | lock-free: LL/SC on the boards, a tagged CAS on the host; not on Cortex-M0+ | 262 | 132 | 534–578 | 674–1370 | `std::boxed::Box`-like API on top of a lock-free memory pool (source: src/pool/boxed.rs:1 at e1b4a3f) |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | lwIP | STABLE-2_2_1_RELEASE, 77dcd25 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 236 | 20 | 298–344 | 384–1268 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | bertmelis/MemoryPool | main 5073178 (unreleased; after v0.1.0) | none on the boards; std::mutex on the host | 124 | 5 | 568–620 | 762–1574 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] | tools v1.21.13 | Luhaosong001/memx | 8ae5a2c (no release; "v0.1.0" in its commit message) | none: one context | 200 | 36 | 230–278 | 318–1160 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 428 | 136 | 1055–1083 | 1264–1942 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 384 | 136 | 622–670 | 820–1844 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 424 | 136 | 1051–1083 | 1264–1942 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 300 | 136 | 633–677 | 820–1844 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | RIOT | 9c9a6ab (the ring buffers' pin) | none | 128 | 8 | 927–983 | 3688–4784 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | Eclipse ThreadX | v6.5.2.202603b_rel, b2868c3 | interrupts off (TX_DISABLE), the release's port for each core | 720 | 192 | 662–722 | 716–1580 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | – | – | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 219–275 | 294–1186 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | – | – | none | – | – | 225 | 1110 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

**`pair`**: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 55–59 | 47–48 | 120–148 | 94–126 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 55–59 | 46–47 | 178–220 | 174–212 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 36–38 | 51–62 | 88–140 | 128–178 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 29–37 | 32–43 | 78–133 | 112–182 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 25 | 15 | 68–94 | 52–64 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] | tools v1.21.1 | 31–32 | 34–35 | 86–106 | 80–122 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 56–60 | 54–60 | 178–216 | 184–252 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 44–64 | 38–56 |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] | tools v1.21.13 | 18–20 | 32–35 | 58–80 | 67–96 |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] | tools v1.21.13 | 89–92 | 128–146 | 209–229 | 192–1080 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 57–67 | 98–114 | 181–222 | 183–1062 |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] | tools v1.21.13 | 82–91 | 128–146 | 207–233 | 192–1081 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] | tools v1.21.13 | 37–40 | 98–99 | 119–133 | 178–1062 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 11–14 | 25–31 | 54–64 | 136–154 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 48–50 | 47–49 | 122–152 | 120–164 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 24 | 25 | 55–79 | 50–70 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 11 | 11 | 54 | 38 |

**`pair_full`**: the same with 31 of the 32 blocks held. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 55 | 47–48 | 120–148 | 94–126 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 55–58 | 47 | 191–224 | 174–218 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 36–43 | 50–58 | 88–140 | 128–178 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 220–234 | 162–181 | 272–1114 | 250–1132 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 24 | 15 | 68–94 | 54–64 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] | tools v1.21.1 | 31 | 34–35 | 86–106 | 80–122 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 56–57 | 54–57 | 178–220 | 188–252 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 11 | 10 | 44–64 | 38–56 |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] | tools v1.21.13 | 18–20 | 33–36 | 58–80 | 68–96 |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] | tools v1.21.13 | 647–661 | 128–144 | 1174–1371 | 191–1071 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 341–352 | 98–114 | 472–1318 | 178–1062 |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] | tools v1.21.13 | 647–657 | 128–146 | 1176–1380 | 192–1079 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] | tools v1.21.13 | 290–297 | 95–99 | 379–1191 | 178–1062 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 11–14 | 25–31 | 54–64 | 136–154 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 48–50 | 47–49 | 122–152 | 120–164 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 24 | 25 | 55–79 | 50–70 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 11 | 11 | 54 | 38 |

**`fill_drain_lifo`**: 8 times: 32 allocs, then 32 frees in reverse order. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 50 | 42 | 107–119 | 94–109 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 38 | 35–37 | 155–189 | 132–189 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 31–32 | 46–47 | 87–113 | 117–131 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 122 | 95–98 | 179–588 | 176–605 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 18 | 9 | 49–61 | 25–35 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] | tools v1.21.1 | 26 | 29 | 70–79 | 80–105 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 50 | 45–46 | 163–195 | 155–190 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 5 | 5 | 21–35 | 20–35 |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] | tools v1.21.13 | 12 | 28 | 35–51 | 49–61 |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] | tools v1.21.13 | 81–82 | 122–123 | 169–191 | 167–1043 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 52 | 89–94 | 142–194 | 150–1033 |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] | tools v1.21.13 | 362 | 122–123 | 683–780 | 167–1043 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] | tools v1.21.13 | 161–162 | 89–94 | 228–624 | 149–1033 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 5 | 20–21 | 21–35 | 113–133 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 43–45 | 42–43 | 99–121 | 103–133 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 20 | 21 | 35–50 | 35–51 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 5 | 5 | 35 | 21 |

**`fill_drain_fifo`**: 8 times: 32 allocs, then 32 frees in the order of the allocs. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 50 | 42 | 107–119 | 94–109 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 38 | 36–37 | 156–189 | 132–190 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 31–32 | 46–48 | 87–115 | 120–132 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 122 | 96–97 | 178–588 | 176–605 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 18 | 9 | 49–61 | 25–35 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] | tools v1.21.1 | 26 | 29 | 70–79 | 80–105 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 50 | 46–47 | 163–195 | 156–191 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 5 | 5 | 21–35 | 20–35 |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] | tools v1.21.13 | 12 | 28 | 36–51 | 49–61 |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] | tools v1.21.13 | 82 | 123 | 171–191 | 167–1042 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 53 | 90–94 | 143–195 | 151–1034 |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] | tools v1.21.13 | 362 | 123 | 683–780 | 167–1043 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] | tools v1.21.13 | 161–162 | 90–94 | 229–623 | 149–1034 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 5 | 21 | 22–36 | 116–135 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 43–45 | 42–43 | 99–121 | 103–133 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 20 | 21 | 35–50 | 35–51 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 5 | 5 | 35 | 21 |

**`mixed`**: 512 calls from a fixed seed, the pool between 25 % and 75 % full. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 54–55 | 45 | 113–133 | 94–117 |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 47–49 | 41–42 | 174–201 | 159–205 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 34–41 | 51–56 | 88–147 | 142–163 |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 89–94 | 76–82 | 144–422 | 160–424 |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 21 | 12 | 58–73 | 40–50 |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] | tools v1.21.1 | 29 | 32 | 78–92 | 80–113 |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 53–55 | 50–53 | 170–207 | 174–223 |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 8 | 8 | 33–50 | 29–45 |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] | tools v1.21.13 | 15–17 | 30–32 | 54–67 | 59–79 |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] | tools v1.21.13 | 94–100 | 125–134 | 221–258 | 180–1062 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 60–66 | 95–104 | 179–229 | 168–1048 |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] | tools v1.21.13 | 260 | 125–134 | 531–589 | 180–1066 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] | tools v1.21.13 | 117–119 | 94–101 | 202–437 | 164–1047 |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 8–11 | 23–28 | 38–52 | 125–147 |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 47–49 | 46–48 | 112–137 | 111–149 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 22 | 23 | 47–65 | 43–60 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 8 | 8 | 44 | 29 |

**`empty`**: 256 allocs on an exhausted pool, each of which must fail; no free. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../libs/atomic-pool/pools/atomic-pool/configs/atomic-pool/records/pools-2026-12-13/stm32h723.json)[1] (2026-12-13, tools v1.18.1) | tools v1.19.0 | 30 | – | 86–106 | – |
| [C_Allocator fb_allocator (C)](../../libs/c-allocator/pools/c-allocator/configs/c-allocator/records/pools-2026-12-13/stm32h723.json)[2] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 44–45 | – | 250–290 | – |
| [CMSIS-RTX osRtxMemoryPool (C)](../../libs/cmsis-rtx-mempool/pools/cmsis-rtx-mempool/configs/cmsis-rtx/records/pools-2026-12-13/stm32h723.json) (2026-12-13, tools v1.19.0) | tools v1.19.0 | 18 | – | 84–98 | – |
| [Contiki-NG memb (C)](../../libs/contiki-ng/pools/contiki-memb/configs/contiki/records/pools-2026-12-13/stm32h723.json)[3] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 215 | – | 270–1110 | – |
| [ETL etl::pool (C++)](../../libs/etl/pools/etl-pool/configs/etl/records/pools-2026-12-13/stm32h723.json)[4] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 7 | – | 32–50 | – |
| [heapless pool, BoxPool (Rust)](../../records/pools/stm32h723/adapter_heapless.json)[5] | tools v1.21.1 | 21 | – | 70–76 | – |
| [lwIP memp (C)](../../libs/lwip/pools/lwip-memp/configs/lwip/records/pools-2026-12-13/stm32h723.json)[6] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 48–49 | – | 162–184 | – |
| [MemoryPool Fixed (C++)](../../libs/memorypool/pools/memorypool/configs/memorypool/records/pools-2026-12-13/stm32h723.json)[7] (2026-12-13, tools v1.19.0) | tools v1.19.0 | 4 | – | 19–34 | – |
| [memx (C)](../../records/pools/stm32h723/adapter_memx.json)[8] | tools v1.21.13 | 6 | – | 32–50 | – |
| [pool-allocator, hash (C)](../../records/pools/stm32h723/adapter_aajll_hash.json)[9] | tools v1.21.13 | 599–600 | – | 1070–1255 | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32h723/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 311–312 | – | 385–1258 | – |
| [pool-allocator, linear (C)](../../records/pools/stm32h723/adapter_aajll.json)[11] | tools v1.21.13 | 595–596 | – | 1068–1255 | – |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32h723/adapter_aajll_vol.json)[12] | tools v1.21.13 | 267 | – | 302–1156 | – |
| [RIOT memarray (C)](../../libs/riot/pools/riot-memarray/configs/riot/records/pools-2026-12-13/stm32h723.json)[13] (2026-12-13, tools v1.19.0) | tools v1.20.0 | 4 | – | 19–34 | – |
| [ThreadX block pool (C)](../../libs/threadx/pools/threadx-block-pool/configs/threadx/records/pools-2026-12-13/stm32h723.json)[14] (2026-12-13, tools v1.19.0) | tools v1.21.7 | 41–42 | – | 112–144 | – |
| [reference free list, interrupts off (ours)](../../records/pools/stm32h723/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 19 | – | 34–49 | – |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 4 | – | 34 | – |

</details>

Cache off: The NUCLEO-H723ZG runs at 520 MHz with 3 flash wait states (voltage scale 0), as ST's template for the board sets it (`firmware/common/stm32h723/board.h`, method version 3). RM0468 (Table 16) requires 3 wait states for its AXI clock of 260 MHz. The numbers with the cache off carry the 3 wait states.

</details>

<details id="nucleo-g0b1re" markdown="1">
<summary><strong>NUCLEO-G0B1RE</strong>, 64 MHz, method version 3: 14 configurations and a row of ours, <code>pair</code> alloc 22–150 cycles with the cache on</summary>

NUCLEO-G0B1RE (STM32G0B1RET6, Cortex-M0+), 64 MHz. Method version 3, at 64 MHz, with the board's option registers in every record.

<div class="onectx"><strong>Use from interrupts was tested</strong> in a series of its own, the concurrency series: an interrupt at every cycle of a call, on every board, with controls that must be caught (<a href="method-pools.html#use-from-interrupts">method</a>). What it observed is in each board's fold-out "Use from interrupts"; a library used in a way it does not document is never called failing. The numbers in the tables are of one context.</div>

Pattern `pair`: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call, and of the one call of init: the range over the eight placements, first pass. Flash: code and constants; RAM: beyond the blocks and their canaries.

| Configuration · pin | Tools | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | alloc, cache on | free, cache on | alloc, cache off | free, cache off | Documented use from interrupts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] · 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | tools v1.19.0 | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 948 | 4 | 110–117 | 131 | 101 | 65 | 122 | 77–79 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] · v2.1.0, 497b465 | tools v1.19.0 | ALLOC_LOCK_NONE, the library's default without threads | 356 | 45 | 84–92 | 94–102 | 106 | 93–99 | 124–130 | 113–115 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) · v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | tools v1.19.0 | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 256 | 24 | 355 | 499–557 | 50–53 | 65–66 | 58–60 | 79–83 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] · release/v5.2, 4ccd1a3 | tools v1.20.0 | none (cooperative processes) | 224 | 44 | 1021–1025 | 1441–1443 | 57–59 | 66–68 | 69 | 79 | – |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] · 20.49.0, 7d604f2 (the ring buffers' pin) | tools v1.20.0 | none (the header documents none) | 172 | 25 | 69–71 | 99 | 56–59 | 28–29 | 67–69 | 32 | – |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] · STABLE-2_2_1_RELEASE, 77dcd25 | tools v1.19.0 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 260 | 20 | 404–406 | 609–615 | 72–77 | 78–82 | 82–90 | 96–98 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] · main 5073178 (unreleased; after v0.1.0) | tools v1.19.0 | none on the boards; std::mutex on the host | 136 | 5 | 1127–1128 | 1652–1712 | 23 | 25 | 26–28 | 27–29 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] · 8ae5a2c (no release; "v0.1.0" in its commit message) | tools v1.21.13 | none: one context | 196 | 36 | 386 | 579–583 | 40–41 | 89–90 | 48 | 103 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 448 | 136 | 1336–1339 | 1958–1960 | 148–150 | 273–275 | 186–188 | 425 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 408 | 136 | 1294–1295 | 1912–1914 | 129–130 | 265–267 | 165–167 | 413–415 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 432 | 136 | 1336–1339 | 1958–1960 | 139–141 | 273–275 | 173–175 | 425 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 324 | 136 | 1294–1295 | 1912–1914 | 80–84 | 265–267 | 102 | 413–415 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] · 9c9a6ab (the ring buffers' pin) | tools v1.20.0 | none | 140 | 8 | 3349–3350 | 3840 | 22 | 115 | 24 | 128–130 | – |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] · v6.5.2.202603b_rel, b2868c3 | tools v1.21.7 | interrupts off (TX_DISABLE), the release's port for each core | 780 | 192 | 940–943 | 1202–1264 | 76–77 | 66–71 | 90–92 | 75–77 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 316–317 | 454–512 | 28–31 | 28 | 33–35 | 32 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | none | – | – | 317 | 454 | 22 | 21 | 24 | 21 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

The same numbers with your own weights: the [comparison page for this board](compare-pools.html#board=nucleo-g0b1re&scen=pair).

<details id="nucleo-g0b1re-use-from-interrupts" markdown="1">
<summary>Use from interrupts on this board (the concurrency series)</summary>

**Use from interrupts.** What the concurrency series observed with an interrupt at every cycle of the main context's alloc or free, cache off and on, in the classes of its method: within the library's documentation (passed, or a finding), ours, outside the library's documentation (only what was observed), and our controls, which must be caught. The longest wait of an interrupt is shown where the configuration takes interrupts off as built. Not part of any score. A library is tested only in the use its documentation covers: where it documents no use from interrupts, the cell is “not applicable”.

built here with ALLOC_LOCK_CMSIS_RTOS2 against CMSIS 6 headers (af1b110), no kernel linked, -D__PROGRAM_START=_start as CMSIS sets for picolibc (the project's own build of this option uses CMSIS 5 headers and -D__PROGRAM_START=1); the option's code only saves PRIMASK and masks interrupts (the concurrency series, bundle 301)

C_Allocator has two rows: the build the one-context numbers come from (no lock, the library's default on a bare-metal toolchain) and a build of its own with its lock option ALLOC_LOCK_CMSIS_RTOS2, which is not timed in one context.

memx has two rows: as it is (no lock; an interrupt handler and the main loop sharing it are outside its documentation) and with the protection its documentation asks for (interrupts off, in our adapter).

pool-allocator has two rows: as it is (no lock; two writers are outside its documentation) and with the exclusion its documentation asks of the caller for two writers (an interrupt mask, in our adapter).

| Configuration | Tools | Documented use from interrupts | Observed in the concurrency series | Trials | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] | tools v1.19.0 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) | [<span class="v-ok">passed</span>: nothing observed in 79388 trials; an interrupt waited at most 26 cycles with the cache off, 20 with it on](../../records/pools-isr/stm32g0b1/adapter_atomic_pool.json) | 79388 | 55 of 370 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] | tools v1.19.0 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) | not applicable | – | – |
| [C_Allocator fb_allocator, ALLOC_LOCK_CMSIS_RTOS2 (C)](../../records/pools-isr/b301/stm32g0b1/adapter_c_allocator_lock.json); a build of its own, not timed above | tools v1.19.0 | ALLOC_LOCK_CMSIS_RTOS2  Cortex-M PRIMASK interrupt masking (CMSIS-Core), for any CMSIS-RTOS2 kernel (RTX5, FreeRTOS, ...). ... With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc()/ALLOC_Free() may also be called from an interrupt. (source: src/LockGuard.h:20-21, :30-32 at 497b465) | [<span class="v-ok">passed</span>: nothing observed in 96164 trials; an interrupt waited at most 50 cycles with the cache off, 40 with it on](../../records/pools-isr/b301/stm32g0b1/adapter_c_allocator_lock.json) | 96164 | 50 of 142 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) | tools v1.19.0 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) | [<span class="v-ok">passed</span>: nothing observed in 67892 trials; an interrupt waited at most 22 cycles with the cache off, 16 with it on](../../records/pools-isr/stm32g0b1/adapter_cmsis_rtx.json) | 67892 | 29 of 115 |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] | tools v1.20.0 | – | not applicable | – | – |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] | tools v1.20.0 | – | not applicable | – | – |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] | tools v1.19.0 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) | [<span class="v-ok">passed</span>: nothing observed in 77200 trials; an interrupt waited at most 30 cycles with the cache off, 23 with it on](../../records/pools-isr/stm32g0b1/adapter_lwip.json) | 77200 | 31 of 105 |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] | tools v1.19.0 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) | not applicable | – | – |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | not applicable | – | – |
| [memx, interrupts off (C)](../../records/pools-isr/stm32g0b1/adapter_memx_lock.json); a build of its own, not timed above | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | [<span class="v-ok">passed</span>: nothing observed in 76944 trials; an interrupt waited at most 115 cycles with the cache off, 92 with it on](../../records/pools-isr/stm32g0b1/adapter_memx_lock.json) | 76944 | 9 of 95 |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear, interrupts off (C)](../../records/pools-isr/stm32g0b1/adapter_aajll_lock.json); a build of its own, not timed above | tools v1.21.13 | "Two writers could both read the same flag as free and both claim the slot, so writers that share a pool need the caller's own exclusion, such as a mutex or a masked interrupt." (source: docs/design.md:51 at 54d9610) | [<span class="v-ok">passed</span>: nothing observed in 262058 trials; an interrupt waited at most 1271 cycles with the cache off, 944 with it on](../../records/pools-isr/stm32g0b1/adapter_aajll_lock.json) | 262058 | 52 of 192 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] | tools v1.20.0 | – | not applicable | – | – |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] | tools v1.21.7 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) | [<span class="v-ok">passed</span>: nothing observed in 75808 trials; an interrupt waited at most 31 cycles with the cache off, 25 with it on](../../records/pools-isr/stm32g0b1/adapter_threadx.json) | 75808 | 34 of 336 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) | [<span class="v-ok">passed</span>: nothing observed in 52540 trials; an interrupt waited at most 20 cycles with the cache off, 16 with it on](../../records/pools-isr/stm32g0b1/adapter_ref_primask.json) | 52540 | 7 of 48 |
| reference free list (ours; the baseline, timed in the same images; not a library); the control without a lock | tools v1.2 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) | [<span class="v-ok">caught</span> in 1552 of 48128 trials](../../records/pools-isr/stm32g0b1/adapter_ref.json) | 48128 | 13 of 42 |
| broken: interrupts on too early in alloc (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 2448 of 52092 trials; an interrupt waited at most 14 cycles with the cache off, 13 with it on](../../records/pools-isr/stm32g0b1/adapter_broken_isr_alloc.json) | 52092 | 11 of 44 |
| broken: interrupts on too early in free (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 1620 of 52540 trials; an interrupt waited at most 20 cycles with the cache off, 16 with it on](../../records/pools-isr/stm32g0b1/adapter_broken_isr_free.json) | 52540 | 8 of 44 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="nucleo-g0b1re-every-pattern" markdown="1">
<summary>Every pattern on this board: bytes and init, and <code>pair</code>, <code>pair_full</code>, <code>fill_drain_lifo</code>, <code>fill_drain_fifo</code>, <code>mixed</code>, <code>empty</code></summary>

**Bytes and init.** Flash: the library's and the adapter's code and constants at `-O2`, measured in the board's images; RAM: beyond the 32 blocks of 32 bytes and the canaries. Init: cycles of one call that creates the pool in the adapter's storage, the range over the eight placements, first pass.

| Configuration | Tools | Library | Pin | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | Documented use from interrupts |
|---|---|---|---|---|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] | tools v1.19.0 | embassy-rs/atomic-pool | 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 948 | 4 | 110–117 | 131 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] | tools v1.19.0 | endurodave/C_Allocator | v2.1.0, 497b465 | ALLOC_LOCK_NONE, the library's default without threads | 356 | 45 | 84–92 | 94–102 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) | tools v1.19.0 | CMSIS-RTX | v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 256 | 24 | 355 | 499–557 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] | tools v1.20.0 | Contiki-NG | release/v5.2, 4ccd1a3 | none (cooperative processes) | 224 | 44 | 1021–1025 | 1441–1443 | – |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] | tools v1.20.0 | ETL | 20.49.0, 7d604f2 (the ring buffers' pin) | none (the header documents none) | 172 | 25 | 69–71 | 99 | – |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] | tools v1.19.0 | lwIP | STABLE-2_2_1_RELEASE, 77dcd25 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 260 | 20 | 404–406 | 609–615 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] | tools v1.19.0 | bertmelis/MemoryPool | main 5073178 (unreleased; after v0.1.0) | none on the boards; std::mutex on the host | 136 | 5 | 1127–1128 | 1652–1712 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] | tools v1.21.13 | Luhaosong001/memx | 8ae5a2c (no release; "v0.1.0" in its commit message) | none: one context | 196 | 36 | 386 | 579–583 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 448 | 136 | 1336–1339 | 1958–1960 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 408 | 136 | 1294–1295 | 1912–1914 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 432 | 136 | 1336–1339 | 1958–1960 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 324 | 136 | 1294–1295 | 1912–1914 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] | tools v1.20.0 | RIOT | 9c9a6ab (the ring buffers' pin) | none | 140 | 8 | 3349–3350 | 3840 | – |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] | tools v1.21.7 | Eclipse ThreadX | v6.5.2.202603b_rel, b2868c3 | interrupts off (TX_DISABLE), the release's port for each core | 780 | 192 | 940–943 | 1202–1264 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | – | – | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 316–317 | 454–512 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | – | – | none | – | – | 317 | 454 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

**`pair`**: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] | tools v1.19.0 | 101 | 65 | 122 | 77–79 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] | tools v1.19.0 | 106 | 93–99 | 124–130 | 113–115 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) | tools v1.19.0 | 50–53 | 65–66 | 58–60 | 79–83 |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] | tools v1.20.0 | 57–59 | 66–68 | 69 | 79 |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] | tools v1.20.0 | 56–59 | 28–29 | 67–69 | 32 |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] | tools v1.19.0 | 72–77 | 78–82 | 82–90 | 96–98 |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] | tools v1.19.0 | 23 | 25 | 26–28 | 27–29 |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 89–90 | 48 | 103 |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] | tools v1.21.13 | 148–150 | 273–275 | 186–188 | 425 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 129–130 | 265–267 | 165–167 | 413–415 |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] | tools v1.21.13 | 139–141 | 273–275 | 173–175 | 425 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] | tools v1.21.13 | 80–84 | 265–267 | 102 | 413–415 |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] | tools v1.20.0 | 22 | 115 | 24 | 128–130 |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] | tools v1.21.7 | 76–77 | 66–71 | 90–92 | 75–77 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 28–31 | 28 | 33–35 | 32 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 22 | 21 | 24 | 21 |

**`pair_full`**: the same with 31 of the 32 blocks held. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] | tools v1.19.0 | 101 | 65 | 122 | 77–79 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] | tools v1.19.0 | 106 | 93–99 | 124–130 | 113–115 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) | tools v1.19.0 | 50–53 | 65–66 | 58–60 | 79–83 |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] | tools v1.20.0 | 305–307 | 345–347 | 441–503 | 544 |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] | tools v1.20.0 | 50–52 | 28–29 | 56–58 | 32 |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] | tools v1.19.0 | 72–77 | 78–82 | 82–90 | 96–98 |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] | tools v1.19.0 | 23 | 25 | 26–28 | 27–29 |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 133–135 | 48 | 172 |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] | tools v1.21.13 | 1013–1107 | 273–275 | 1359–1423 | 425 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 809–898 | 265–267 | 1091–1155 | 413–415 |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] | tools v1.21.13 | 1007–1102 | 273–275 | 1351–1415 | 425 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] | tools v1.21.13 | 766–852 | 265–267 | 1032–1094 | 413–415 |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] | tools v1.20.0 | 22 | 115 | 24 | 128–130 |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] | tools v1.21.7 | 76–77 | 66–71 | 90–92 | 75–77 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 28–31 | 28 | 33–35 | 32 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 22 | 21 | 24 | 21 |

**`fill_drain_lifo`**: 8 times: 32 allocs, then 32 frees in reverse order. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] | tools v1.19.0 | 101 | 65 | 122 | 77–79 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] | tools v1.19.0 | 106 | 93–99 | 124–130 | 113–115 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) | tools v1.19.0 | 50–53 | 65–66 | 58–60 | 79–83 |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] | tools v1.20.0 | 181–183 | 206–208 | 255–286 | 312 |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] | tools v1.20.0 | 55–58 | 28–29 | 65–67 | 32 |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] | tools v1.19.0 | 72–74 | 78–82 | 82–90 | 96–98 |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] | tools v1.19.0 | 23 | 25 | 26–28 | 27–29 |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 118–120 | 48 | 150 |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] | tools v1.21.13 | 148–150 | 273–275 | 186–188 | 425 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 129–130 | 265–267 | 165–167 | 413–415 |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] | tools v1.21.13 | 573–622 | 273–275 | 762–795 | 425 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] | tools v1.21.13 | 425–465 | 265–267 | 567–598 | 413–415 |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] | tools v1.20.0 | 22 | 115 | 24 | 128–130 |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] | tools v1.21.7 | 76–77 | 66–71 | 90–92 | 75–77 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 28–31 | 28 | 33–35 | 32 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 22 | 21 | 24 | 21 |

**`fill_drain_fifo`**: 8 times: 32 allocs, then 32 frees in the order of the allocs. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] | tools v1.19.0 | 101 | 65 | 122 | 77–79 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] | tools v1.19.0 | 106 | 93–99 | 124–130 | 113–115 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) | tools v1.19.0 | 50–53 | 65–66 | 58–60 | 79–83 |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] | tools v1.20.0 | 181–183 | 206–208 | 255–286 | 312 |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] | tools v1.20.0 | 55–58 | 28–29 | 65–67 | 32 |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] | tools v1.19.0 | 72–77 | 78–82 | 82–90 | 96–98 |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] | tools v1.19.0 | 23 | 25 | 26–28 | 27–29 |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 118–120 | 48 | 150 |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] | tools v1.21.13 | 148–150 | 273–275 | 186–188 | 425 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 129–130 | 265–267 | 165–167 | 413–415 |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] | tools v1.21.13 | 573–622 | 273–275 | 762–795 | 425 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] | tools v1.21.13 | 425–465 | 265–267 | 567–598 | 413–415 |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] | tools v1.20.0 | 22 | 115 | 24 | 128–130 |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] | tools v1.21.7 | 76–77 | 66–71 | 90–92 | 75–77 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 28–31 | 28 | 33–35 | 32 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 22 | 21 | 24 | 21 |

**`mixed`**: 512 calls from a fixed seed, the pool between 25 % and 75 % full. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] | tools v1.19.0 | 101 | 65 | 122 | 77–79 |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] | tools v1.19.0 | 106 | 93–99 | 124–130 | 113–115 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) | tools v1.19.0 | 50–53 | 65–66 | 58–60 | 79–83 |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] | tools v1.20.0 | 132–134 | 150–152 | 182–201 | 219 |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] | tools v1.20.0 | 55–58 | 28–29 | 65–67 | 32 |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] | tools v1.19.0 | 72–77 | 78–82 | 82–90 | 96–98 |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] | tools v1.19.0 | 23 | 25 | 26–28 | 27–29 |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 113–115 | 48 | 142 |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] | tools v1.21.13 | 157–160 | 273–275 | 198–201 | 425 |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 136–137 | 265–267 | 175–177 | 413–415 |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] | tools v1.21.13 | 402–432 | 273–275 | 530–551 | 425 |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] | tools v1.21.13 | 291–312 | 265–267 | 384–403 | 413–415 |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] | tools v1.20.0 | 22 | 115 | 24 | 128–130 |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] | tools v1.21.7 | 76–77 | 66–71 | 90–92 | 75–77 |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 28–31 | 28 | 33–35 | 32 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 22 | 21 | 24 | 21 |

**`empty`**: 256 allocs on an exhausted pool, each of which must fail; no free. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/stm32g0b1/adapter_atomic_pool.json)[1] | tools v1.19.0 | 59–60 | – | 66 | – |
| [C_Allocator fb_allocator (C)](../../records/pools/stm32g0b1/adapter_c_allocator.json)[2] | tools v1.19.0 | 131–138 | – | 148–152 | – |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/stm32g0b1/adapter_cmsis_rtx.json) | tools v1.19.0 | 44–47 | – | 50 | – |
| [Contiki-NG memb (C)](../../records/pools/stm32g0b1/adapter_contiki.json)[3] | tools v1.20.0 | 302–304 | – | 436–500 | – |
| [ETL etl::pool (C++)](../../records/pools/stm32g0b1/adapter_etl.json)[4] | tools v1.20.0 | 39–41 | – | 40–42 | – |
| [lwIP memp (C)](../../records/pools/stm32g0b1/adapter_lwip.json)[6] | tools v1.19.0 | 69–71 | – | 76–82 | – |
| [MemoryPool Fixed (C++)](../../records/pools/stm32g0b1/adapter_memorypool.json)[7] | tools v1.19.0 | 20–21 | – | 23–25 | – |
| [memx (C)](../../records/pools/stm32g0b1/adapter_memx.json)[8] | tools v1.21.13 | 34–35 | – | 39 | – |
| [pool-allocator, hash (C)](../../records/pools/stm32g0b1/adapter_aajll_hash.json)[9] | tools v1.21.13 | 971–1067 | – | 1303–1365 | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 782–878 | – | 1050–1112 | – |
| [pool-allocator, linear (C)](../../records/pools/stm32g0b1/adapter_aajll.json)[11] | tools v1.21.13 | 962–1058 | – | 1290–1352 | – |
| [pool-allocator, linear, volatile (C)](../../records/pools/stm32g0b1/adapter_aajll_vol.json)[12] | tools v1.21.13 | 740–830 | – | 994–1058 | – |
| [RIOT memarray (C)](../../records/pools/stm32g0b1/adapter_riot.json)[13] | tools v1.20.0 | 19–20 | – | 21 | – |
| [ThreadX block pool (C)](../../records/pools/stm32g0b1/adapter_threadx.json)[14] | tools v1.21.7 | 76–78 | – | 87–89 | – |
| [reference free list, interrupts off (ours)](../../records/pools/stm32g0b1/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 25–28 | – | 30–32 | – |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 19 | – | 21 | – |

</details>

</details>

<details id="sam-d20-xplained-pro" markdown="1">
<summary><strong>SAM D20 Xplained Pro</strong>, 48 MHz, method version 3: 14 configurations and a row of ours, <code>pair</code> alloc 19–157 cycles with the cache on</summary>

SAM D20 Xplained Pro (ATSAMD20J18A, Cortex-M0+), 48 MHz. Method version 3, at 48 MHz, with the board's option registers in every record.

<div class="onectx"><strong>Use from interrupts was tested</strong> in a series of its own, the concurrency series: an interrupt at every cycle of a call, on every board, with controls that must be caught (<a href="method-pools.html#use-from-interrupts">method</a>). What it observed is in each board's fold-out "Use from interrupts"; a library used in a way it does not document is never called failing. The numbers in the tables are of one context.</div>

Pattern `pair`: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call, and of the one call of init: the range over the eight placements, first pass. Flash: code and constants; RAM: beyond the blocks and their canaries.

| Configuration · pin | Tools | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | alloc, cache on | free, cache on | alloc, cache off | free, cache off | Documented use from interrupts |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] · 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | tools v1.19.0 | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 948 | 4 | 99–103 | 111 | 99–101 | 66 | 114 | 72 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] · v2.1.0, 497b465 | tools v1.19.0 | ALLOC_LOCK_NONE, the library's default without threads | 356 | 45 | 74–79 | 83 | 104–107 | 94 | 116 | 102 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) · v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | tools v1.19.0 | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 256 | 24 | 353–355 | 485 | 49–50 | 66 | 55 | 74 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] · release/v5.2, 4ccd1a3 | tools v1.20.0 | none (cooperative processes) | 224 | 44 | 1005–1008 | 1293 | 57 | 65–67 | 63 | 72 | – |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] · 20.49.0, 7d604f2 (the ring buffers' pin) | tools v1.20.0 | none (the header documents none) | 172 | 25 | 60–61 | 84 | 56–57 | 26 | 61 | 28 | – |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] · STABLE-2_2_1_RELEASE, 77dcd25 | tools v1.19.0 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 260 | 20 | 397–400 | 564 | 67–73 | 79–82 | 77 | 87 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] · main 5073178 (unreleased; after v0.1.0) | tools v1.19.0 | none on the boards; std::mutex on the host | 136 | 5 | 1120–1123 | 1510 | 20–21 | 22 | 23 | 24 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] · 8ae5a2c (no release; "v0.1.0" in its commit message) | tools v1.21.13 | none: one context | 196 | 36 | 383 | 540 | 40–41 | 86 | 44 | 95 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 448 | 136 | 1330–1332 | 1809 | 156–157 | 280–282 | 179 | 388 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 408 | 136 | 1288 | 1733 | 137–139 | 271–272 | 155 | 373 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 432 | 136 | 1330–1332 | 1809 | 145–146 | 280–282 | 166 | 388 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] · v2.2.0, 54d9610 | tools v1.21.13 | none: one writer | 324 | 136 | 1288 | 1733 | 82–84 | 271–272 | 94 | 373 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] · 9c9a6ab (the ring buffers' pin) | tools v1.20.0 | none | 140 | 8 | 3091–3186 | 3540 | 19 | 109 | 20 | 117 | – |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] · v6.5.2.202603b_rel, b2868c3 | tools v1.21.7 | interrupts off (TX_DISABLE), the release's port for each core | 780 | 192 | 941–942 | 1127 | 77 | 64–66 | 87 | 70 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 312–313 | 441 | 26–27 | 25 | 31 | 29 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | none | – | – | 312 | 441 | 19 | 18 | 20 | 18 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

The same numbers with your own weights: the [comparison page for this board](compare-pools.html#board=sam-d20-xpro&scen=pair).

<details id="sam-d20-xplained-pro-use-from-interrupts" markdown="1">
<summary>Use from interrupts on this board (the concurrency series)</summary>

**Use from interrupts.** What the concurrency series observed with an interrupt at every cycle of the main context's alloc or free, cache off and on, in the classes of its method: within the library's documentation (passed, or a finding), ours, outside the library's documentation (only what was observed), and our controls, which must be caught. The longest wait of an interrupt is shown where the configuration takes interrupts off as built. Not part of any score. A library is tested only in the use its documentation covers: where it documents no use from interrupts, the cell is “not applicable”.

built here with ALLOC_LOCK_CMSIS_RTOS2 against CMSIS 6 headers (af1b110), no kernel linked, -D__PROGRAM_START=_start as CMSIS sets for picolibc (the project's own build of this option uses CMSIS 5 headers and -D__PROGRAM_START=1); the option's code only saves PRIMASK and masks interrupts (the concurrency series, bundle 301)

C_Allocator has two rows: the build the one-context numbers come from (no lock, the library's default on a bare-metal toolchain) and a build of its own with its lock option ALLOC_LOCK_CMSIS_RTOS2, which is not timed in one context.

memx has two rows: as it is (no lock; an interrupt handler and the main loop sharing it are outside its documentation) and with the protection its documentation asks for (interrupts off, in our adapter).

pool-allocator has two rows: as it is (no lock; two writers are outside its documentation) and with the exclusion its documentation asks of the caller for two writers (an interrupt mask, in our adapter).

| Configuration | Tools | Documented use from interrupts | Observed in the concurrency series | Trials | Instructions reached by an interrupt |
|---|---|---|---|---:|---:|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] | tools v1.19.0 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) | [<span class="v-ok">passed</span>: nothing observed in 74139 trials; an interrupt waited at most 23 cycles with the cache off, 21 with it on](../../records/pools-isr/samd20/adapter_atomic_pool.json) | 74139 | 55 of 370 |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] | tools v1.19.0 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) | not applicable | – | – |
| [C_Allocator fb_allocator, ALLOC_LOCK_CMSIS_RTOS2 (C)](../../records/pools-isr/b301/samd20/adapter_c_allocator_lock.json); a build of its own, not timed above | tools v1.19.0 | ALLOC_LOCK_CMSIS_RTOS2  Cortex-M PRIMASK interrupt masking (CMSIS-Core), for any CMSIS-RTOS2 kernel (RTX5, FreeRTOS, ...). ... With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc()/ALLOC_Free() may also be called from an interrupt. (source: src/LockGuard.h:20-21, :30-32 at 497b465) | [<span class="v-ok">passed</span>: nothing observed in 88628 trials; an interrupt waited at most 49 cycles with the cache off, 44 with it on](../../records/pools-isr/b301/samd20/adapter_c_allocator_lock.json) | 88628 | 50 of 142 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) | tools v1.19.0 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) | [<span class="v-ok">passed</span>: nothing observed in 61672 trials; an interrupt waited at most 22 cycles with the cache off, 19 with it on](../../records/pools-isr/samd20/adapter_cmsis_rtx.json) | 61672 | 29 of 115 |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] | tools v1.20.0 | – | not applicable | – | – |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] | tools v1.20.0 | – | not applicable | – | – |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] | tools v1.19.0 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) | [<span class="v-ok">passed</span>: nothing observed in 70360 trials; an interrupt waited at most 29 cycles with the cache off, 25 with it on](../../records/pools-isr/samd20/adapter_lwip.json) | 70360 | 31 of 105 |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] | tools v1.19.0 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) | not applicable | – | – |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | not applicable | – | – |
| [memx, interrupts off (C)](../../records/pools-isr/b301/samd20/adapter_memx_lock.json); a build of its own, not timed above | tools v1.21.13 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) | [<span class="v-ok">passed</span>: nothing observed in 71748 trials; an interrupt waited at most 110 cycles with the cache off, 95 with it on](../../records/pools-isr/b301/samd20/adapter_memx_lock.json) | 71748 | 9 of 95 |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [pool-allocator, linear, interrupts off (C)](../../records/pools-isr/samd20/adapter_aajll_lock.json); a build of its own, not timed above | tools v1.21.13 | "Two writers could both read the same flag as free and both claim the slot, so writers that share a pool need the caller's own exclusion, such as a mutex or a masked interrupt." (source: docs/design.md:51 at 54d9610) | [<span class="v-ok">passed</span>: nothing observed in 253037 trials; an interrupt waited at most 1296 cycles with the cache off, 882 with it on](../../records/pools-isr/samd20/adapter_aajll_lock.json) | 253037 | 52 of 192 |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] | tools v1.21.13 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) | not applicable | – | – |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] | tools v1.20.0 | – | not applicable | – | – |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] | tools v1.21.7 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) | [<span class="v-ok">passed</span>: nothing observed in 69212 trials; an interrupt waited at most 29 cycles with the cache off, 25 with it on](../../records/pools-isr/samd20/adapter_threadx.json) | 69212 | 34 of 336 |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) | [<span class="v-ok">passed</span>: nothing observed in 45984 trials; an interrupt waited at most 18 cycles with the cache off, 14 with it on](../../records/pools-isr/samd20/adapter_ref_primask.json) | 45984 | 7 of 48 |
| reference free list (ours; the baseline, timed in the same images; not a library); the control without a lock | tools v1.2 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) | [<span class="v-ok">caught</span> in 1688 of 41592 trials](../../records/pools-isr/samd20/adapter_ref.json) | 41592 | 13 of 42 |
| broken: interrupts on too early in alloc (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 2176 of 45984 trials; an interrupt waited at most 15 cycles with the cache off, 13 with it on](../../records/pools-isr/samd20/adapter_broken_isr_alloc.json) | 45984 | 11 of 44 |
| broken: interrupts on too early in free (our control) | tools v1.2 | – | [<span class="v-ok">caught</span> in 1620 of 45984 trials; an interrupt waited at most 18 cycles with the cache off, 14 with it on](../../records/pools-isr/samd20/adapter_broken_isr_free.json) | 45984 | 8 of 44 |

<p class="mute">Colours: <span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> <span class="v-ok">caught</span> passed within its documentation, nothing observed outside its documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> a failure within its documentation, or our control not caught. The text says the same.</p>

</details>

<details id="sam-d20-xplained-pro-every-pattern" markdown="1">
<summary>Every pattern on this board: bytes and init, and <code>pair</code>, <code>pair_full</code>, <code>fill_drain_lifo</code>, <code>fill_drain_fifo</code>, <code>mixed</code>, <code>empty</code></summary>

**Bytes and init.** Flash: the library's and the adapter's code and constants at `-O2`, measured in the board's images; RAM: beyond the 32 blocks of 32 bytes and the canaries. Init: cycles of one call that creates the pool in the adapter's storage, the range over the eight placements, first pass.

| Configuration | Tools | Library | Pin | Lock as built | Flash bytes | RAM bytes | Init, cache on | Init, cache off | Documented use from interrupts |
|---|---|---|---|---|---:|---:|---:|---:|---|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] | tools v1.19.0 | embassy-rs/atomic-pool | 2.0.1, ab88f3c (the head; no tag v2.0.1 exists) | atomic bitmap; on Cortex-M0+ portable-atomic's unsafe-assume-single-core | 948 | 4 | 99–103 | 111 | unsafe impl<T, const N: usize, const K: usize> Sync for PoolStorageImpl<T, N, K> {} (source: src/lib.rs:35 at ab88f3c (code)) |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] | tools v1.19.0 | endurodave/C_Allocator | v2.1.0, 497b465 | ALLOC_LOCK_NONE, the library's default without threads | 356 | 45 | 74–79 | 83 | Bare-metal toolchains without threads support (e.g. arm-none-eabi as used by STM32duino and the Raspberry Pi Pico cores, or AVR) have no std::mutex, so there the default is no lock: pick an RTOS option if the allocators are used from more than one task. With an interrupt-masking option (FreeRTOS on Cortex-M or ESP32, ThreadX, Zephyr, CMSIS-RTOS2), ALLOC_Alloc() and ALLOC_Free() may also be called from an interrupt. (source: README.md:390 at 497b465) |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) | tools v1.19.0 | CMSIS-RTX | v5.9.1, b566de4 (with CMSIS 6 af1b110, Cortex_DFP cd38dbb) | LDREX/STREX on Armv7-M and Armv8-M; interrupts off on Armv6-M | 256 | 24 | 353–355 | 485 | May be called from Interrupt Service Routines if the parameter timeout is set to 0. ... This function may be called from Interrupt Service Routines. (source: https://arm-software.github.io/CMSIS_6/latest/RTOS2/group__CMSIS__RTOS__PoolMgmt.html (osMemoryPoolAlloc, osMemoryPoolFree: Note)) |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] | tools v1.20.0 | Contiki-NG | release/v5.2, 4ccd1a3 | none (cooperative processes) | 224 | 44 | 1005–1008 | 1293 | – |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] | tools v1.20.0 | ETL | 20.49.0, 7d604f2 (the ring buffers' pin) | none (the header documents none) | 172 | 25 | 60–61 | 84 | – |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] | tools v1.19.0 | lwIP | STABLE-2_2_1_RELEASE, 77dcd25 | SYS_ARCH_PROTECT: our port, interrupts off (shims/lwip/sys_arch.c) | 260 | 20 | 397–400 | 564 | Perform a "fast" protect. This could be implemented by disabling interrupts for an embedded system or by using a semaphore or mutex. (source: src/include/lwip/sys.h:486-488 at 77dcd25) |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] | tools v1.19.0 | bertmelis/MemoryPool | main 5073178 (unreleased; after v0.1.0) | none on the boards; std::mutex on the host | 136 | 5 | 1120–1123 | 1510 | The memory pool is not thread safe (source: src/Fixed.h:16 at 5073178 (#warning)) |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] | tools v1.21.13 | Luhaosong001/memx | 8ae5a2c (no release; "v0.1.0" in its commit message) | none: one context | 196 | 36 | 383 | 540 | "非线程安全：单核裸机在 ISR 与主循环共享时需要关中断保护" [not thread-safe: on single-core bare metal, an ISR and the main loop that share it need interrupts off as protection; ours in English] (source: README.md:71-72 at 8ae5a2c) |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 448 | 136 | 1330–1332 | 1809 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 408 | 136 | 1288 | 1733 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 432 | 136 | 1330–1332 | 1809 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] | tools v1.21.13 | aajll/pool-allocator | v2.2.0, 54d9610 | none: one writer | 324 | 136 | 1288 | 1733 | One context, which may be a task, a control loop or an interrupt handler, calls `pool_init`, `pool_acquire` and `pool_release`. (source: docs/design.md:48 at 54d9610) |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] | tools v1.20.0 | RIOT | 9c9a6ab (the ring buffers' pin) | none | 140 | 8 | 3091–3186 | 3540 | – |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] | tools v1.21.7 | Eclipse ThreadX | v6.5.2.202603b_rel, b2868c3 | interrupts off (TX_DISABLE), the release's port for each core | 780 | 192 | 941–942 | 1127 | Initialization, threads, timers, and ISRs ... This is the only valid option if the service is called from a non-thread; e.g., Initialization, timer, or ISR. (source: https://raw.githubusercontent.com/eclipse-threadx/rtos-docs/refs/heads/main/rtos-docs/threadx/chapter4.md (tx_block_allocate and tx_block_release: Allowed From; tx_block_allocate: wait_option)) |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | – | – | PRIMASK around each call: a row of ours, not a library | 120 | 12 | 312–313 | 441 | the reference with interrupts off (PRIMASK) around each call: a row of ours, not a library (source: kinds/pools/adapter_ref.c (POOL_PRIMASK)) |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | – | – | none | – | – | 312 | 441 | the baseline: no lock; measured in one context only (source: kinds/pools/adapter_ref.c) |

**`pair`**: alloc, then free of the same block, 256 times, the pool almost empty. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] | tools v1.19.0 | 99–101 | 66 | 114 | 72 |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] | tools v1.19.0 | 104–107 | 94 | 116 | 102 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) | tools v1.19.0 | 49–50 | 66 | 55 | 74 |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] | tools v1.20.0 | 57 | 65–67 | 63 | 72 |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] | tools v1.20.0 | 56–57 | 26 | 61 | 28 |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] | tools v1.19.0 | 67–73 | 79–82 | 77 | 87 |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] | tools v1.19.0 | 20–21 | 22 | 23 | 24 |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 86 | 44 | 95 |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] | tools v1.21.13 | 156–157 | 280–282 | 179 | 388 |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 137–139 | 271–272 | 155 | 373 |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] | tools v1.21.13 | 145–146 | 280–282 | 166 | 388 |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] | tools v1.21.13 | 82–84 | 271–272 | 94 | 373 |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] | tools v1.20.0 | 19 | 109 | 20 | 117 |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] | tools v1.21.7 | 77 | 64–66 | 87 | 70 |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 26–27 | 25 | 31 | 29 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 19 | 18 | 20 | 18 |

**`pair_full`**: the same with 31 of the 32 blocks held. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] | tools v1.19.0 | 99–102 | 66 | 114 | 72 |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] | tools v1.19.0 | 104–107 | 94 | 116 | 102 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) | tools v1.19.0 | 49–50 | 66 | 55 | 74 |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] | tools v1.20.0 | 305 | 345–347 | 435 | 506 |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] | tools v1.20.0 | 49 | 26 | 52 | 28 |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] | tools v1.19.0 | 67–73 | 79–82 | 77 | 87 |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] | tools v1.19.0 | 20–21 | 22 | 23 | 24 |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 144 | 44 | 164 |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] | tools v1.21.13 | 961–963 | 280–282 | 1383 | 388 |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 758–759 | 271–272 | 1081 | 373 |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] | tools v1.21.13 | 953–955 | 280–282 | 1375 | 388 |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] | tools v1.21.13 | 704–705 | 271–272 | 1024 | 373 |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] | tools v1.20.0 | 19 | 109 | 20 | 117 |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] | tools v1.21.7 | 77 | 64–66 | 87 | 70 |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 26–27 | 25 | 31 | 29 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 19 | 18 | 20 | 18 |

**`fill_drain_lifo`**: 8 times: 32 allocs, then 32 frees in reverse order. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] | tools v1.19.0 | 100–102 | 66 | 114 | 72 |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] | tools v1.19.0 | 104–107 | 94 | 116 | 102 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) | tools v1.19.0 | 49–50 | 66 | 55 | 74 |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] | tools v1.20.0 | 181 | 205–207 | 249 | 289 |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] | tools v1.20.0 | 54–55 | 26 | 59 | 28 |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] | tools v1.19.0 | 67–73 | 79–82 | 77 | 87 |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] | tools v1.19.0 | 20–21 | 22 | 23 | 24 |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 125 | 44 | 142 |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] | tools v1.21.13 | 156–157 | 280–282 | 179 | 388 |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 137–139 | 271–272 | 155 | 373 |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] | tools v1.21.13 | 550–552 | 280–282 | 770 | 388 |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] | tools v1.21.13 | 394–395 | 271–272 | 559 | 373 |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] | tools v1.20.0 | 19 | 109 | 20 | 117 |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] | tools v1.21.7 | 77 | 64–66 | 87 | 70 |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 26–27 | 25 | 31 | 29 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 19 | 18 | 20 | 18 |

**`fill_drain_fifo`**: 8 times: 32 allocs, then 32 frees in the order of the allocs. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] | tools v1.19.0 | 100–102 | 66 | 114 | 72 |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] | tools v1.19.0 | 104–107 | 94 | 116 | 102 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) | tools v1.19.0 | 49–50 | 66 | 55 | 74 |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] | tools v1.20.0 | 181 | 205–207 | 249 | 289 |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] | tools v1.20.0 | 54–55 | 26 | 59 | 28 |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] | tools v1.19.0 | 67–73 | 79–82 | 77 | 87 |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] | tools v1.19.0 | 20–21 | 22 | 23 | 24 |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 125 | 44 | 142 |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] | tools v1.21.13 | 156–157 | 280–282 | 179 | 388 |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 137–139 | 271–272 | 155 | 373 |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] | tools v1.21.13 | 550–552 | 280–282 | 770 | 388 |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] | tools v1.21.13 | 394–395 | 271–272 | 559 | 373 |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] | tools v1.20.0 | 19 | 109 | 20 | 117 |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] | tools v1.21.7 | 77 | 64–66 | 87 | 70 |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 26–27 | 25 | 31 | 29 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 19 | 18 | 20 | 18 |

**`mixed`**: 512 calls from a fixed seed, the pool between 25 % and 75 % full. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] | tools v1.19.0 | 100–102 | 66 | 114 | 72 |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] | tools v1.19.0 | 104–107 | 94 | 116 | 102 |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) | tools v1.19.0 | 49–50 | 66 | 55 | 74 |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] | tools v1.20.0 | 132 | 150–152 | 176 | 203 |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] | tools v1.20.0 | 54–55 | 26 | 59 | 28 |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] | tools v1.19.0 | 67–73 | 79–82 | 77 | 87 |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] | tools v1.19.0 | 20–21 | 22 | 23 | 24 |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] | tools v1.21.13 | 40–41 | 118 | 44 | 134 |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] | tools v1.21.13 | 165–166 | 280–282 | 192 | 388 |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 144–146 | 271–272 | 165 | 373 |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] | tools v1.21.13 | 391–393 | 280–282 | 533 | 388 |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] | tools v1.21.13 | 272–273 | 271–272 | 376 | 373 |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] | tools v1.20.0 | 19 | 109 | 20 | 117 |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] | tools v1.21.7 | 77 | 64–66 | 87 | 70 |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 26–27 | 25 | 31 | 29 |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 19 | 18 | 20 | 18 |

**`empty`**: 256 allocs on an exhausted pool, each of which must fail; no free. Cycles per call: the range over the eight placements, first pass.

| Configuration | Tools | alloc, cache on | free, cache on | alloc, cache off | free, cache off |
|---|---|---:|---:|---:|---:|
| [atomic-pool (Rust)](../../records/pools/samd20/adapter_atomic_pool.json)[1] | tools v1.19.0 | 55–56 | – | 60 | – |
| [C_Allocator fb_allocator (C)](../../records/pools/samd20/adapter_c_allocator.json)[2] | tools v1.19.0 | 118–119 | – | 130 | – |
| [CMSIS-RTX osRtxMemoryPool (C)](../../records/pools/samd20/adapter_cmsis_rtx.json) | tools v1.19.0 | 41 | – | 45 | – |
| [Contiki-NG memb (C)](../../records/pools/samd20/adapter_contiki.json)[3] | tools v1.20.0 | 298–299 | – | 429 | – |
| [ETL etl::pool (C++)](../../records/pools/samd20/adapter_etl.json)[4] | tools v1.20.0 | 34 | – | 35 | – |
| [lwIP memp (C)](../../records/pools/samd20/adapter_lwip.json)[6] | tools v1.19.0 | 62–66 | – | 69 | – |
| [MemoryPool Fixed (C++)](../../records/pools/samd20/adapter_memorypool.json)[7] | tools v1.19.0 | 17–18 | – | 20 | – |
| [memx (C)](../../records/pools/samd20/adapter_memx.json)[8] | tools v1.21.13 | 30–31 | – | 33 | – |
| [pool-allocator, hash (C)](../../records/pools/samd20/adapter_aajll_hash.json)[9] | tools v1.21.13 | 908 | – | 1326 | – |
| [pool-allocator, hash, volatile (C)](../../records/pools/samd20/adapter_aajll_hash_vol.json)[10] | tools v1.21.13 | 717–718 | – | 1040 | – |
| [pool-allocator, linear (C)](../../records/pools/samd20/adapter_aajll.json)[11] | tools v1.21.13 | 897 | – | 1313 | – |
| [pool-allocator, linear, volatile (C)](../../records/pools/samd20/adapter_aajll_vol.json)[12] | tools v1.21.13 | 672 | – | 989 | – |
| [RIOT memarray (C)](../../records/pools/samd20/adapter_riot.json)[13] | tools v1.20.0 | 16–17 | – | 17 | – |
| [ThreadX block pool (C)](../../records/pools/samd20/adapter_threadx.json)[14] | tools v1.21.7 | 72 | – | 82 | – |
| [reference free list, interrupts off (ours)](../../records/pools/samd20/adapter_ref_primask.json) (our reference free list with interrupts off; not a library) | tools v1.2 | 23–24 | – | 28 | – |
| reference free list (ours; the baseline, timed in the same images; not a library) | tools v1.2 | 16 | – | 17 | – |

</details>

</details>

<details id="notes-to-the-tables" markdown="1">
<summary>Notes to the tables: atomic-pool (Rust), C_Allocator fb_allocator (C), Contiki-NG memb (C), ETL etl::pool (C++), heapless pool, BoxPool (Rust), lwIP memp (C), MemoryPool Fixed (C++), memx (C), pool-allocator, hash (C), pool-allocator, hash, volatile (C), pool-allocator, linear (C), pool-allocator, linear, volatile (C), RIOT memarray (C), ThreadX block pool (C)</summary>

[1] To use it, you must add a dependency on `portable-atomic` and enable one of its features to specify how the polyfilling is done. The feature is typically `unsafe-assume-single-core` for single-core chips running in supervisor mode, or `critical-section` otherwise.

[2] C_Allocator treats an exhausted pool as a fault and calls `FaultHandler()`; the adapter's handler counts the call and returns, and `ALLOC_Alloc` then gives NULL (scenario empty).

[3] no statement about interrupts or threads found in os/lib/memb.h at 4ccd1a3

[4] no statement about interrupts or threads found in include/etl/pool.h at 7d604f2

[5] The adapter changed with the pin (tools-v1.18): since 0.9.4 it carries a block across the C interface with Box::into_raw/from_raw; at 0.9.1 it kept the live boxes in a table, about twenty more instructions per call and a 128-byte table, both in that pin's numbers. At 0.9.4 each block is 4 bytes longer, which takes the table's 128 bytes back, so the RAM moves by 4 bytes only. The cost numbers of the two pins are not of the same adapter. heapless is not built for the Cortex-M0+ (its documentation).

[6] SYS_ARCH_PROTECT here is our port: interrupts off

[7] MemoryPool is measured at its main branch, commit `5073178`, which is not a release. The project's only release, v0.1.0, spaces the blocks of `MemoryPool::Fixed` by the size of a pointer, so blocks of 32 bytes overlap (our host check of v0.1.0 shows filling block 0 changing 24 of block 1's 32 bytes, [checks/memorypool_v010.cpp](../../kinds/pools/checks/memorypool_v010.cpp)), and it does not build for arm-none-eabi; the author fixed the spacing in pull request #4 (merged 2024-05-14) and made the mutex optional (2024-05-15), with no release since ([kinds/pools/README.md](../../kinds/pools/README.md), "MemoryPool: why the head, not the release").

[8] the storage is a static array aligned to the pointer width, as its header asks: "storage 必须是已对齐的内存" [storage must be aligned memory; ours in English]

[9] built with POOL_LOOKUP_HASH, "Start the scan at the saved next-index cursor"; C11 atomics

[10] built with POOL_LOOKUP_HASH; volatile flags, single-core (as above)

[11] built with POOL_LOOKUP_LINEAR, "Scan from index 0 upwards" (its default); C11 atomics

[12] built with POOL_LOOKUP_LINEAR; volatile flags, "Correct only on single-core targets where a naturally-aligned byte/word store is a single, indivisible instruction" (one core here)

[13] no statement about interrupts or threads found in sys/include/memarray.h at 9c9a6ab

[14] ThreadX runs without its scheduler (`kinds/pools/tx_kernel_stubs.c`); the stubs are never reached with `TX_NO_WAIT`. Its RAM bytes include a pointer in front of every block.

</details>

<!-- /table:pools -->

<details id="what-the-tables-show" markdown="1">
<summary><strong>What the tables show</strong>: rows not told apart from the reference, interrupts off around the reference, the cache, the Cortex-M0+ boards, the bytes</summary>

Each sentence names the rows it rests on; the rows are those of the tables
above (open a board). Cycles are quoted as the tables give them, in whole
cycles, alloc before free; whether two ranges overlap is judged on the
records' unrounded means.

<!-- text:pools-tables -->

- **Not told apart from the reference free list.** In `pair`, the alloc
  range of RIOT memarray overlaps the baseline's on all six boards, with the
  cache on and off (cache on: nRF5340 DK 10 against 10, Raspberry Pi Pico 2
  H 10–11 against 11, NUCLEO-G474RE 17 against 17, NUCLEO-H723ZG 11–14
  against 11, NUCLEO-G0B1RE 22 against 22, SAM D20 Xplained Pro 19 against
  19); its free does not (nRF5340 DK, cache on: 57 against 9). MemoryPool
  Fixed overlaps the baseline in both `pair` figures on the NUCLEO-G474RE,
  with the cache on (13–17 and 13–17 against 17 and 17) and off (32–34 and
  30–33 against 33 and 31); in `pair` alloc on the NUCLEO-H723ZG, with the
  cache on (11 against 11) and off (44–64 against 54); and in `pair` alloc
  on the nRF5340 DK with the cache off (39–51 against 49). No other
  library's `pair` figure overlaps the baseline's.
- **Interrupts off around the reference.** Our row "reference free list,
  interrupts off" is the baseline's free list with interrupts off (PRIMASK)
  around each call; the two rows differ by that lock and by where their code
  lies (the baseline is in every image's fixed part). With the cache on, in
  `pair`, our row gives 14 and 12 against the baseline's 10 and 9 on the
  nRF5340 DK, 15–16 and 13 against 11 and 10 on the Raspberry Pi Pico 2 H,
  24 and 25 against 11 and 11 on the NUCLEO-H723ZG, 28–31 and 28 against 22
  and 21 on the NUCLEO-G0B1RE, and 26–27 and 25 against 19 and 18 on the SAM
  D20 Xplained Pro. On the NUCLEO-G474RE its alloc range begins 0.02 cycles
  above the baseline's (17–21 against 17), and its free range overlaps the
  baseline's (16–20 against 17).
- **A library's own lock is not measured apart.** The column "Lock as built"
  gives each configuration's lock. No build of a library without its lock
  was run, so a library's lock is in its figures together with the rest of
  its code, and two libraries with different locks differ in both.
- **The cache.** With the cache off, every `pair` figure, the baseline's
  included, is higher than with the cache on on the nRF5340 DK, the
  Raspberry Pi Pico 2 H, the NUCLEO-G474RE and the NUCLEO-H723ZG. On the
  Raspberry Pi Pico 2 H, whose code is then read from the external QSPI
  flash on every fetch ([CRC method](method-crc.md), "What is measured"),
  each is 22 to 54 times its figure with the cache on (the baseline's alloc:
  493 against 11). On the NUCLEO-G0B1RE and the SAM D20 Xplained Pro a
  cache-off figure is at most 1.57 and 1.39 times its cache-on figure, and
  the baseline's free is the same in both (21 and 18).
- **The two Cortex-M0+ boards** (NUCLEO-G0B1RE, SAM D20 Xplained Pro).
  heapless pool, BoxPool is not built for them; its row says why.
  atomic-pool takes 948 flash bytes there against 560–608 on the other four
  boards (its lock as built: atomic bitmap; on Cortex-M0+ portable-atomic's
  unsafe-assume-single-core). On the SAM D20 Xplained Pro every figure with
  the cache off is the same at all eight placements.
- **The bytes.** A configuration's RAM bytes are the same on all six boards.
  Its flash bytes differ between the boards by at most 60 (ThreadX block
  pool: 720–780), but for atomic-pool's (560–948, above).

<!-- /text:pools-tables -->

</details>
