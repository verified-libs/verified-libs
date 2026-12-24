"""Which pins of libs.lock (../nrf5340-rb-bench/fetch-libs.sh: "<name> <commit>" per line) belong to a stress record's
libraries (tools-v1.4.2, the reviewer's ruling (b) of 2026-12-09): a record of the stress tests (decode.py,
decode_xcore.py, ../rb-mp-stress/decode.py) pins only what its image builds. A library is named as the records name it;
the controls, the mutants and libraries without a libs.lock entry (the nRF5 SDK: nrf5-sdk.lock) pin nothing here (the
two-interrupt test's control: its source is fixed by the record's tree commit, source_commit), and so does a library
not named here. A Rust library brings the Rust crates its build takes (the "rs-" pins). test_record_form.py checks that
each library named here is one of the tests' tables'."""

PINS = {
    # the ISR test (decode.py LIBS, decode_xcore.py)
    "pxq RingBuffer_PackedState (C++)": ["pxq-ringbuffer-cortex"],
    "pxq RingBuffer_PackedState, CrossCore (C++)": ["pxq-ringbuffer-cortex"],
    "lwrb (C)": ["lwrb"], "lwrb + PRIMASK lock (C)": ["lwrb"],
    "AndersKaloer Ring-Buffer (C)": ["anders-ringbuffer"],
    "ETL queue_spsc_isr (C++)": ["etl"], "ETL queue_spsc_atomic (C++)": ["etl"],
    "ETL queue_spsc_locked (C++)": ["etl"], "ETL queue_lockable + PRIMASK lock (C++)": ["etl"],
    "QuantumLeaps LFRB (C)": ["qp-lfrb"],
    "EmbeddedArtistry cbuf threadsafe (C)": ["embeddedartistry"],
    "micoring SPSC mode (C)": ["micoring"],
    "diffstorm cb (C)": ["diffstorm-cb", "diffstorm-cb-547d0812"],
    "RIOT tsrb (C)": ["riot"],
    "Contiki-NG ringbuf (C)": ["contiki-ng"],
    "rigtorp SPSCQueue (C++)": ["rigtorp-spscqueue"],
    "wizard97 as shipped (C++)": ["wizard97-ringbuf"], "wizard97 + PRIMASK macros (C++)": ["wizard97-ringbuf"],
    "polycratia spscring (C++)": ["polycratia-spscring"],
    "rt-spsc (C++)": ["rt-spsc"],
    "Zephyr ring_buf (C)": ["zephyr-ringbuf"], "Zephyr ring_buf, CONFIG_SMP (C)": ["zephyr-ringbuf"],
    "DNedic lockfree spsc::RingBuf (C++)": ["lockfree-dnedic"],
    "FreeRTOS stream buffer (C)": ["freertos-kernel"],
    "FreeRTOS stream buffer in critical sections (C)": ["freertos-kernel"],
    "Arduino RingBufferN as shipped (C++)": ["arduino-api", "arduino-renesas"],
    "Arduino SafeRingBufferN (C++)": ["arduino-api", "arduino-renesas"],
    "RT-Thread rt_ringbuffer, no lock (C)": ["rt-thread"],
    "RT-Thread rt_ringbuffer + interrupt lock (C)": ["rt-thread"],
    "Mbed CE CircularBuffer (C++)": ["mbed-ce"],
    "moodycamel ReaderWriterQueue (C++)": ["moodycamel-rwq"],
    "heapless spsc::Queue (Rust)": ["heapless"], "bbqueue (Rust)": ["bbqueue"],
    "embassy-sync Pipe (Rust)": ["embassy"],
    # the two-interrupt test (../rb-mp-stress/decode.py LIBS, OWN)
    "pxq RingBuffer_PackedState, Topology::MPSC": ["pxq-ringbuffer-cortex"],
    "pxq RingBuffer_PackedState, Topology::SPMC": ["pxq-ringbuffer-cortex"],
    "pxq RingBuffer_PackedState, Topology::MPMC": ["pxq-ringbuffer-cortex"],
    "pxq RingBuffer_PackedState, Topology::MPSC, reserve/commit": ["pxq-ringbuffer-cortex"],
    "pxq Topology::CrossCore MPSC, OneCoreLock (C++)": ["pxq-ringbuffer-cortex"],
    "pxq Topology::CrossCore SPMC, OneCoreLock (C++)": ["pxq-ringbuffer-cortex"],
    "RIOT tsrb": ["riot"], "wizard97 + PRIMASK macros": ["wizard97-ringbuf"],
    "DNedic lockfree mpmc::Queue": ["lockfree-dnedic"], "heapless mpmc::Queue (Rust)": ["heapless"],
    # tools-v1.9: the ISR test's BIP=1 slots 45-46 and the two-interrupt test's XLOCK=1 slots 12-17
    "DNedic lockfree spsc::BipartiteBuf (C++)": ["lockfree-dnedic"], "ETL bip_buffer_spsc_atomic (C++)": ["etl"],
    "deaod spsc_queue (C++)": ["deaod-spsc-queue"],   # DQ=1 slot 47
    # MI=1 slots 48-50
    "micoring SPSC padded mode (C)": ["micoring"], "micoring SPSC shadow mode (C)": ["micoring"],
    "micoring SPSC padded + shadow mode (C)": ["micoring"],
    "pxq Topology::CrossCore MPSC, LDREX/STREX lock (C++)": ["pxq-ringbuffer-cortex"],
    "pxq Topology::CrossCore MPSC, SIO spinlock (C++)": ["pxq-ringbuffer-cortex"],
    "pxq Topology::CrossCore MPSC reserve/commit, LDREX/STREX lock (C++)": ["pxq-ringbuffer-cortex"],
    "pxq Topology::CrossCore MPSC reserve/commit, SIO spinlock (C++)": ["pxq-ringbuffer-cortex"],
    "pxq Topology::CrossCore MPMC, LDREX/STREX lock (C++)": ["pxq-ringbuffer-cortex"],
    "pxq Topology::CrossCore MPMC, SIO spinlock (C++)": ["pxq-ringbuffer-cortex"],
}
# pinning nothing: the controls and mutants (the tools' own) and the nRF5 SDK (its zip lock). A library not named
# here pins nothing in form 2: only libraries whose records go public are named (the reviewer, 2026-12-09); the
# records of any other are decoded with --record-form 1 or a lab-side addition
NONE = {"broken (negative control)", "Nordic nrf_ringbuf (C)"}


def none(name):
    return name in NONE or name.startswith("mutant: ") or name.startswith("control:")


def pins_for(names, pinned):
    """The lines of pinned (libs_pinned) that belong to names: their PINS, and the "rs-" crates when one is Rust."""
    want = {p for n in names for p in PINS.get(n, [])}
    rust = any(n.endswith("(Rust)") for n in names)
    return [l for l in pinned if l.split()[:1] and (l.split()[0] in want or (rust and l.split()[0].startswith("rs-")))]
