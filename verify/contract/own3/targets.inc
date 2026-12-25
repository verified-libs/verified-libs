/* The one-core contract check's table for micoring's three further SPSC modes (v1.0.1; tools-v1.21.35): own3/run.sh
 * builds contract.cpp with this table in place of its own and changes nothing else in it, as own2/ does. Each row is
 * the benchmark adapter (../../firmware/nrf5340-rb-bench/adapters_own/adapter_micoring_modes.c), its copy calls.
 * In the shadow modes a block call may move fewer elements than fit or are held, at least one when any (UP_TO). Its
 * zero-copy interface is a ring of its own and is not in this table (GenMC, the wrap check and the ISR test have it).
 * The control and the mutants are contract.cpp's own, so the run shows that the check finds what it should. */
extern "C" {
extern const rb_adapter adapter_micoring_padded, adapter_micoring_shadow, adapter_micoring_both;
extern const rb_adapter adapter_broken;
extern const rb_adapter adapter_mut_count_nolock, adapter_mut_count_poplock, adapter_mut_full_nowrap,
                        adapter_mut_drain_reread;
}
static const Target targets[] = {
    { "micoring SPSC padded mode", &adapter_micoring_padded, "spsc", 1 },
    { "micoring SPSC shadow mode", &adapter_micoring_shadow, "spsc", 1, false, UP_TO,
      "micoring docs/CONCURRENCY.md:72-77: each side works from its copy of the other side's index, refreshed when it says full or empty" },
    { "micoring SPSC padded + shadow mode", &adapter_micoring_both, "spsc", 1, false, UP_TO,
      "micoring docs/CONCURRENCY.md:72-77: each side works from its copy of the other side's index, refreshed when it says full or empty" },
    { "control: broken", &adapter_broken, "spsc", 0 },
    { "mutant: count_nolock", &adapter_mut_count_nolock, "spsc", 0 },
    { "mutant: count_poplock", &adapter_mut_count_poplock, "spsc", 0 },
    { "mutant: full_nowrap", &adapter_mut_full_nowrap, "spsc", 0 },
    { "mutant: drain_reread", &adapter_mut_drain_reread, "spsc", 0 },
};
