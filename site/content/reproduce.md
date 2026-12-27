# Reproduce our results

Every number on this site comes from a result record: a JSON file that names
the source commit, the toolchain image, the compiler flags, the pinned
library commits and the SHA-256 of the firmware that ran (`fw_sha256`). The
records behind the [comparison](../../site/content/compare.html) are in
[`records/`](../../records/README.md). You can check them at three levels,
and each level needs less trust in us than the one before.

| Level | What you need | What it shows |
|---|---|---|
| 1. Rebuild the firmware | Linux, Podman, no board | The firmware we ran is what the named commit builds |
| 2. Run it on your own board | One of the six boards | Your board gives the same cycle counts and the same test verdicts |
| 3. Rebuild the toolchain image | Podman, an hour | The compilers are what the recipe says, not something we changed |

## 1. Rebuild the firmware, without a board

**First the toolchain image.** Every record names the image its firmware was built in. There are four, each built on
top of the one before, so build as far as the kind you want:

| To rebuild the records of | Build the images |
|---|---|
| ring buffers, CRC, memory pools, software timers | 2026-11-05 and 2026-11-13 |
| Protocol Buffers | these two and 2026-11-29 |
| cryptographic primitives | all four |

The first two take about 8 GB of disk, all four about 10 GB. All four download about 1.5 GB, most of it for the first.
Built from nothing on 2026-12-23, on a connection of about 1 MB/s, they took 36 minutes, 32 of them for the first.

In a clone of the public repository, at its top:

```sh
# 2026-11-05: compilers, GenMC, CBMC, Rust
podman build -t verified-libs/toolchain:2026-11-05 -f toolchain/Containerfile toolchain

# 2026-11-13: ring buffers, CRC, pools and timers
mkdir -p ../images/rust ../images/wheels
curl -f --fail-early "https://static.rust-lang.org/dist/2026-10-15/rust-std-1.99.1-{thumbv7em,thumbv8m.main}-none-eabi.tar.xz" -o "../images/rust/rust-std-1.99.1-#1-none-eabi.tar.xz"
podman build -t verified-libs/toolchain:2026-11-13 -f toolchain/rust-targets/Containerfile ../images/rust
```

For Protocol Buffers and the cryptographic primitives, go on:

```sh
# 2026-11-29: Protocol Buffers
H=https://files.pythonhosted.org/packages
curl -f --fail-early --remote-name-all --output-dir ../images/wheels \
    $H/22/df/c799fe7a05ef16ba853a59db01f3a2c5f7d0676469589ccc4874f76a2a88/protobuf-7.36.1-cp310-abi3-manylinux2014_x86_64.whl \
    $H/50/91/1bc18ec13f07fb77e1327cbbaeabbeb5dcf1cfe17fe8def9f4cd86fec4b4/grpcio_tools-1.84.0-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.whl \
    $H/21/d7/94240c7fae121ff1f116dcf04a3b7ee0216a06832c704310363f72638d4c/grpcio-1.84.0-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.whl \
    $H/a3/dc/17031897dae0efacfea57dfd3a82fdd2a2aeb58e0ff71b77b87e44edc772/setuptools-80.9.0-py3-none-any.whl \
    $H/49/d3/b8441a820a491ddfc024b0b0cf0393375b75ea13866d9c66727e54c2fc80/typing_extensions-4.16.0-py3-none-any.whl
podman build -t verified-libs/toolchain:2026-11-29 -f toolchain/protobuf/Containerfile ../images/wheels
```

For the cryptographic primitives, one more:

```sh
# 2026-12-02: cryptographic primitives
podman build -t verified-libs/toolchain:2026-12-02 -f toolchain/i386/Containerfile toolchain/i386
```

**Then the records.** The speed benchmark, one record per board and configuration, eight images each:

```sh
bash firmware/nrf5340-rb-bench/oneverify.sh records/bench-v2/stm32g474/*.json
```

The first line of a record is its name and the answer, `MATCH` or `DIFFERS`. What belongs to it is indented below it: how
many images were compared, the reasons where it differs, and notes. For example, of a CRC record (its last note, the
ground, is left out here; its forms are below):

```
samd20/adapter_etl_crc8_t256_ram: MATCH
  8 images  (this tree, records made at 04a2197a9bf1, verified-libs/toolchain:2026-11-13)
  note: the ELF file differs at placements [0, 4, 8, 12, 16, 20, 24, 28]; the flash bytes are the same, and they decide
```

A note never decides. It says which sources the script took (the "ground"), that the ELF file around the image differs
though the bytes in flash are the same, or that the bundle or the pins of other libraries in this tree are not the
record's. The exit code is 0 when every record matched, 1 when one differs, and 2 when one could not be checked. A record
that holds no result for its board, of a configuration that this tree leaves out there, says `nothing to compare`:
neither answer, and exit code 2 as well.

`verify-build.sh` takes the source of the record's commit, builds the
firmware with the record's settings in the image the record names, and
compares the SHA-256 of the result with the record's `fw_sha256`. It prints
`MATCH` or `DIFFERS` per record. It never touches a board: the build steps
are those of the lab's own run script, which is stopped before its first
probe access. `oneverify.sh` does the same for the records of the speed
benchmark: it builds every image of the board and compares, per record, the
bytes in flash of its eight images (`image_sha256`), the fixed part and the
boot stub. It takes about two minutes per board, the first one longer
(the pinned libraries are fetched). The images of the nRF5340 DK include
one of Nordic's nRF5 SDK, which we may not redistribute: download the zip
that `firmware/nrf5340-rb-bench/nrf5-sdk.lock` names and give it as
`NRF5_SDK=path/to/the/zip` in front of the command. The other five boards
need nothing but the tree and the image.

**An archived series** ([`records/archived.json`](../../records/README.md))
is checked at its own public commit, not against the tree at hand: clone
the public repository with its history, check out the entry's
`public_commit`, and run the same command there on the series' records.
The nRF5340 DK's and the NUCLEO-H723ZG's records from before method
version 3 are such series; the results pages link them under each board.

**Which sources build a record.** A record names the commit it was
measured at, which is in our working repository, not in the public one. What
tells the scripts that the tree you have builds a record's images is the
record's ledger, `records/ledger/libs/<library>/<kind>/<unit>.tsv`: one line
each time a check built the record again, with the image's checksum, the
commit of the library's branch it was built at, the tools version and
`MATCH` or `DIFFERS` ([change log](method.md#log-2026-12-08-branches)). Below
its answer the script notes the ground it took for the record, one of:

```
  note: ground: ledger: MATCH at <library commit> (tools-vX.Y)
  note: ground: proof of tools-vX.Z: MATCH for this record; the library stands on tools-vX.Y: lib <library> at <commit> rebuilds it exactly
  note: ground: ledger: MATCH at <library commit> (tools-vX.Y); this tree's tools are tools-vX.Z, which the library has not taken: the record's own check, at the library's commit: <command>
  note: ground: ledger: MATCH at <library commit> (tools-vX.Y), an older version of the tools than the library now stands on: this tree may build other bytes; how to rebuild it with that version: site/content/reproduce.md, "Records that do not rebuild from a release tree"
```

The first when the record's ledger line says `MATCH` at the tree's tools
version (the `tools` line of the file `RELEASE` at the root of the tree).
The second when the library last passed its check on an older tools version
and the proof of the tree's tools version
(`lab/tools/model/proofs/<version>.tsv`, which built every record with those
tools) says `MATCH` for it. The third when the library last passed its check
on an older tools version and the tree's tools version has no such proof:
the script still builds the record from the tree you have and compares it,
and it prints the command that runs the library's own check at the library's
commit (a worktree of that commit and `lab/tools/model/check-lib.sh`), which
builds the record with the library's own version of the tools. The fourth
when the library has moved on to a newer version since: the script builds
and compares here too, and [the section
below](#records-that-do-not-rebuild-from-a-release-tree) says how to rebuild
the record with its own version. With no ledger line saying `MATCH`, the
script stops for that record (`this tree is not known to rebuild it`) and
names the library's commit to check it at. Our own reference and control
configurations have no such line: for them the script says so and ends with
an error code, and goes on with the others. The bytes in flash, the address
and the record's own pins decide, as before; the ledger only says which
sources to take. Run the scripts from the top of a release tree, or of a
library's branch with the record at its path under `libs/` (the script first
joins the branch with its tools into a temporary tree).

**The stress tests' records** are of two sorts. Those under `records/stress/` are of an archived series; the script takes
their sources from the public repository's own history, so the clone must have it (no `--depth`):

```sh
bash lab/tools/verify-build.sh records/stress/stm32g474-rb-stress-*.json
```

Those under a library, `libs/<library>/rb/<unit>/configs/<id>/records/`, are rebuilt from the tree you have:

```sh
VL_TREE=1 bash lab/tools/verify-build.sh \
    libs/deaod-spsc-queue/rb/deaod-spsc-queue/configs/deaod-spsc-queue/records/overnight-20261212T181843Z/stm32g474-rb-stress-single-20261212T181932Z.json
```

Where the record's last `MATCH` line in the ledger names an older version of the tools than its library's line in
`RELEASE`, build it from the sources of that time instead. Take the row of its library and version:

| Library | Version of the tools | Commit of the tools | Commit of the library |
|---|---|---|---|
| etl | tools-v1.10.2 | `c5fbe0d754b1` | `e24f4ec38ff5` |
| freertos-kernel | tools-v1.10.4 | `9564d15baa17` | `97fc2beafd95` |
| heapless | tools-v1.10.4 | `9564d15baa17` | `8eff893a551d` |
| heapless | tools-v1.18.1 | `7ae97bab1d30` | `fd834ddbfaad` |
| lockfree-dnedic | tools-v1.10.2 | `c5fbe0d754b1` | `b778c0f3e668` |
| lockfree-dnedic | tools-v1.10.4 | `9564d15baa17` | `30fa9196d2a7` |
| lwrb | tools-v1.10.4 | `9564d15baa17` | `c35e8c83370a` |
| pxq-ringbuffer-cortex | tools-v1.10.4 | `9564d15baa17` | `5dc6fafcdd8b` |

and put it into the first line, and the record's path into the second. `../older` must not be there from another row:

```sh
lib=heapless tools=7ae97bab1d30 commit=fd834ddbfaad
record=libs/heapless/rb/heapless/configs/heapless-spsc-queue/records/overnight-20261213T083829Z/stm32g474-rb-stress-block-20261213T084240Z.json
mkdir -p ../older/tools ../older/lib
git archive $tools | tar -x -C ../older/tools
git archive $commit libs/$lib | tar -x -C ../older/lib
python3 -I lab/tools/model/join.py ../older/tree ../older/tools ../older/lib
git archive c0ab5766c421 firmware/common/bundle.py firmware/nrf5340-rb-stress/run.sh \
    firmware/rb-mp-stress/run.sh | tar -x -C ../older/tree
VL_REPO=$(realpath ../older/tree) VL_TREE=1 bash lab/tools/verify-build.sh $record
```

Three build files, from commit `c0ab5766c421`, are newer than the record: they can place an image at the address the
record names. The check is the same: what the rebuilt image puts in flash must be the record's, byte for byte and at
the same address. `VL_REPO` tells the script which tree to build from; without it, it takes the one it lies in.

What cannot be checked this way: a record whose commit is `unknown` or ends
in `+dirty` (made from uncommitted changes). The comparison page uses no
such record; the generator warns if one slips in. Records made with ST's
compilers (`COMPILER=st-gcc`, `st-clang`) need ST's own installer, which we
may not redistribute; those records are not on the comparison page.

### Records that do not rebuild from a release tree

Some records do not rebuild from a release tree, and the script says `DIFFERS`. The measurements stand: each of these
records rebuilds byte for byte with the version of our tools and the commit of the library's branch that its ledger line
names. There are three reasons:

- **The compiler flag `-ffreestanding`.** Our tools now build the C libraries without it ([toolchain](method.md#toolchain)):
  the cryptographic ones from v1.21.41 on, the ring buffers and the pools from v1.21.42 on. Some images changed a little, and
  these records are from before: lwrb, FreeRTOS' stream buffer, ThreadX's block pool and pool-allocator on all six boards;
  pxq on the four boards that are not a Cortex-M0+; and on the two that are, diffstorm's circular buffer, RT-Thread's ring
  buffer and the SHA-256, ChaCha20-Poly1305 and AES-GCM records of the cryptographic C libraries except tiny-crypto-c.
- **Some Rust configurations:** bbqueue, heapless and atomic-pool among the pools, rtic-time, and
  embassy-time on the NUCLEO-G474RE and the NUCLEO-H723ZG. They were measured when the Rust adapters of a kind were
  built together as one crate; each library now has its own.
- **An older record of a library that has been measured again.** The release tree builds what was measured last.

The note under the record says what to do, in one of two ways:

1. **It prints a command** (`git worktree add ... check-lib.sh ...`). Run it as it stands: it rebuilds all the library's
   records with the version of our tools that the library last passed its checks on, and its last line counts them. A
   record that "stays at its earlier tag" needs the second way; `results.tsv` in the directory the line names has each
   record by name.
2. **It names this section.** Then the record needs an older version than its library now stands on. Look it up in
   `records/ledger/libs/<library>/<kind>/<unit>.tsv`: in the record's last `MATCH` line the fourth column is the commit of
   the library's branch and the fifth the version of our tools. This table has the commit of each version:

| Tools version | Commit | Needed for older records of |
|---|---|---|
| tools-v1.2 | `56303ef785ba` | bbqueue, rtic-time, atomic-pool |
| tools-v1.18.1 | `7ae97bab1d30` | bbqueue, rtic-time, atomic-pool, heapless, embassy |
| tools-v1.19.0 | `c0ab5766c421` | diffstorm's circular buffer, NuttX, ThreadX, CRC++ |
| tools-v1.20.0 | `11cdbf8c6d8b` | micoring, QuantumLeaps LFRB, RIOT |
| tools-v1.21.34 | `2b15ffd4e93e` | amosnier's sha-2, WjCryptLib |
| tools-v1.21.36 | `6e1a23e849f6` | micoring |
| tools-v1.21.37 | `762a6cfa02c4` | chachapoly, Monocypher |
| tools-v1.21.38 | `cb29c2f749b2` | ChaChaSlide |
| tools-v1.21.40 | `569541fe9361` | tiny-crypto-c, BearSSL, microcrypt, wolfCrypt, Cifra, Mbed TLS, aes_dust |

In a clone of the public repository, for bbqueue's record of 2026-12-13 on the NUCLEO-G474RE:

```sh
tools=7ae97bab1d30 lib=bbqueue commit=82e30dc3b57e
mkdir -p ../old/tools ../old/lib
git archive $tools | tar -x -C ../old/tools
git archive $commit libs/$lib | tar -x -C ../old/lib
python3 -I ../old/tools/lab/tools/model/join.py ../old/tree ../old/tools ../old/lib
cd ../old/tree
VL_TREE=1 bash firmware/nrf5340-rb-bench/oneverify.sh \
    "$PWD"/../lib/libs/bbqueue/rb/bbqueue/configs/bbqueue/records/bench-v2-2026-12-13/stm32g474.json
```

It prints, all on one line as the scripts of that version did:

```
bench-v2-2026-12-13/stm32g474: MATCH  8 images  (this tree, records made at fbe87f85304d, verified-libs/toolchain:2026-11-13); ELF file differs at placements [0, 4, 8, 12, 16, 20, 24, 28] (flash bytes the same)
```

For the other kinds the script is the one its section names. A record whose ledger path begins with `records/` lies in
the library's branch under `libs/<library>/<kind>/<unit>/files/`.

**Our own reference and test configurations** (the reference pools and timers, the boards' CRC units, and the
deliberately wrong ones that show that a test can fail) have no ledger line, since they belong to no library. For
them the script says `this tree is not known to rebuild it` and ends with exit code 2.

## 2. Run it on your own board

### With one command

Connect one of the six boards by its debug USB port: the board's own debug
probe and its serial port are all the tests need (the Pico 2 through the
Raspberry Pi Debug Probe), no extra probe. Then, in a clone of the
repository:

```sh
./repeat.sh --check            # the tools, the image and the board
./repeat.sh                    # quick: a few benchmark configurations and two stress modes, 15-25 minutes
./repeat.sh --level full       # every benchmark configuration, twice, and every stress mode, 2-4 hours
```

`repeat.sh` recognises the board by its probe's USB identity (with several
connected, choose one with `--board`). For each stress test it takes the
source at the commit of our record of that test; the benchmark it builds
from the tree as it is. For most of our records that gives the same images
byte for byte; level 1 says it per record, and [the section on records that
do not rebuild from a release
tree](#records-that-do-not-rebuild-from-a-release-tree) names the others.
Where the images are the same, the firmware that runs on your board is the
one we ran. It builds in the toolchain image, runs, compares your record
with ours (the benchmark image by image and mean by mean, the stress test
library by library against our night campaign) and packs everything, with
the probe's firmware version, into one archive to send us (below). It needs
Linux, git, Podman, `jq`, Python 3, `probe-rs` 0.32 with its udev rules
(OpenOCD 0.12 for the SAM D20 Xplained Pro) and the toolchain image
(`./repeat.sh --build-image` builds it, about an hour).

Flash writes: each stress test writes the board's flash once. The benchmark
has one image per configuration and placement, packed into bundles that
fill the flash; one bundle is one flash write. The quick level runs up to
six configurations of one bundle (one write), the full level every bundle
of the board (nRF5340 DK 5, NUCLEO-G0B1RE 9, NUCLEO-G474RE 9, NUCLEO-H723ZG
5, SAM D20 Xplained Pro 18, Pico 2 2). `--only bench` or `--only stress`
runs one of the two. For the nRF5340 DK the benchmark also needs Nordic's
nRF5 SDK zip, which we may not redistribute:
`--nrf5-sdk PATH` (`firmware/nrf5340-rb-bench/nrf5-sdk.lock` names the file
and its checksum).

**The nRF5340 DK and a power-on.** The application core's debug port
opens only when UICR.APPROTECT is Unprotected and firmware writes
CTRL-AP.APPROTECT.DISABLE after each reset (nRF5340 Product Specification
v1.6, §8.2 "Access port protection").
- *Since method version 3* our boot stub (`firmware/common/benchboot.c`)
  copies UICR.APPROTECT and UICR.SECUREAPPROTECT into CTRL-AP at every
  boot, so that a board with a bundle of this tree on it stays reachable
  after a power-on. That was shown on our board on 2026-11-26: after a
  power cycle with only our boot stub run, the debug port was open and a
  run without a flash write measured as before
  ([report](../../reports/2026-11-26-method-version-3-reruns.md#the-watched-power-on-of-the-nrf5340-dk-passed)).
- *Bundles from before method version 3* (the archived series): their
  stub does not write CTRL-AP and starts no image after a power-on, so
  with one of them on the board the debug port is locked after any
  power-on, and a write or a run fails.

We recovered a locked board on 2026-11-25 with one command of probe-rs
0.32.0, which erases the application core (CTRL-AP ERASEALL; the network
core is not touched):

```sh
probe-rs read --chip nRF5340_xxAA_APPONLY --allow-erase-all b32 0x00FF8000 1
```

It erases the application core's flash and UICR, and probe-rs then writes
UICR.APPROTECT and UICR.SECUREAPPROTECT to 0x50FA50FA (Unprotected)
itself: the command reads back 0x50FA50FA. Then, with no reset and no
power-on in between, write the bundle and run as usual: each image opens
the port when it starts, and it stays open until the next power-on. The
erase removes everything on the application core, our bundles included.

Only these six board models give numbers that can be compared with ours:
the counts are cycles of a particular core, flash and bus. Results from other
boards are welcome too (below), but as a board of their own.

### Step by step

The boards are listed under [Method](../../site/content/method.md). You need
the board, `probe-rs` 0.32 (OpenOCD 0.12 for the SAM D20 Xplained Pro), `jq`
and the toolchain image.

```sh
cd firmware/nrf5340-rb-bench
BUNDLE=0 bash onebuild.sh table stm32g474            # the images of bundle 0 (fetches the pinned libraries, once)
python3 run-one.py stm32g474 $HOME/my-runs/g474 --bundle 0 --flash --passes 1 \
    --adapter adapter_lwrb,adapter_etl_isr           # one flash write, 16 runs, about 2 minutes
python3 onerecords.py --out $HOME/my-records $HOME/my-runs/g474
cd ../..
lab/tools/compare-records.py records/bench-v2/stm32g474 $HOME/my-records/stm32g474
```

With more than one probe connected, set `PROBE=VID:PID:SERIAL`. The board is
one of `nrf5340`, `stm32g0b1`, `stm32g474`, `stm32h723`, `samd20`, `rp2350`.
Without `BUNDLE` and `--bundle` every bundle of the board is built and run;
without `--adapter` every configuration of the bundles. The eight placements
of a configuration can lie in two bundles; `onerecords.py` makes a record
only of a whole configuration and names those it leaves out. Our records
hold two passes (`--passes 2`).

**Benchmark.** `compare-records.py` first says, image by image, whether your
firmware is the same as ours (the bytes in flash and the address), then
compares every mean of every placement. The counts are cycles of
the core, so your board's clock does not enter. In our lab the same firmware
on the same board gives the same means run after run, so the tolerance is
1 % (`--tol` changes it). We have one specimen of each board; whether a
second specimen agrees to 1 % is exactly what we would like to learn from
you. If your firmware differs (another commit, compiler or flag), the tool
says so first, and then a difference in speed says nothing about the lab:
moving code by a few bytes can change a mean by several percent
([placement](../../site/content/compare.html)).

**Stress test.**

```sh
cd firmware/nrf5340-rb-stress
BOARD=stm32g474 OUTDIR=$HOME/my-runs bash run.sh single     # also: block, dma, sweep, sweep-block, sweep-dma
cd ../rb-mp-stress                                         # two interrupts: several producers or consumers
BOARD=stm32g474 OUTDIR=$HOME/my-runs bash run.sh mpsc       # also: spmc; smp-mpsc, smp-spmc on the Pico 2
```

A stress run is random in its timing, so counts are not compared. What must
agree is the verdict per configuration: the negative control and the
mutants must show errors, and a library that showed none in our record
should show none in yours. `run.sh` exits 0 only if that holds, and
`compare-records.py` lists every configuration where the two records
disagree. A short run can miss a rare defect, so compare runs of similar
length. Short reference runs of both stress tests, one per board and mode,
are in [`records/stress/`](../../records/README.md), and `verify-build.sh`
rebuilds their firmware like the benchmark's, in the archive of version 1
(level 1).

The comparison page's stress counts come from night campaigns of many runs.
Each configuration has its summary of a campaign per board and mode (valid
runs, runs with errors) under its own records (`campaign-<date>/<board>.json`).
`reference.py merge` joins a board's summaries into one, and
`reference.py compare` compares one run of yours with it:

```sh
python3 firmware/nrf5340-rb-stress/reference.py merge $HOME/my-runs/reference-nucleo-g474re.json \
    libs/*/rb/*/configs/*/records/campaign-20261122/nucleo-g474re.json
python3 firmware/nrf5340-rb-stress/reference.py compare \
    $HOME/my-runs/reference-nucleo-g474re.json $HOME/my-runs/stm32g474-rb-stress-single-<time>.json
```

It marks a library NEW if it showed errors, or did not finish, where none of
our runs of that mode did; errors that our runs showed too are listed, not
counted against the run.

## The CRC records

The records of the CRC kind (`records/crc/<board>/<adapter>.json`, one per
board and configuration, eight images each; [`records/`](../../records/README.md))
are checked the same two ways, with the kind's own tools. Both need the
toolchain image `verified-libs/toolchain:2026-11-13` and fetch the
libraries at their pins (`kinds/crc/libs.lock`).

**Rebuild, without a board.**

```sh
bash kinds/crc/bench/crcverify.sh records/crc/stm32g474/*.json
```

For each record it builds every image of the board from the sources of
the record's commit and compares, per image, the bytes in flash
(`image_sha256`), the address, the fixed part, the boot stub, the
toolchain and the layout of the image: `MATCH` or `DIFFERS`. It takes the sources from the tree you have by the record's ledger (level 1,
"Which sources build a record"). The ledger of the time before the branch
model (its files under `records/ledger/crc/`, the entries named `crc/...`)
stays as it was. Time: in our check of the 120 records (2026-11-25, on 6 CPUs)
16 s per board of 20 records, with the libraries already at hand. Without
`VL_LIBS_FROM` the script first fetches the libraries at their pins
(`kinds/crc/libs.lock`), once per board: from a tree exported from this
repository, with nothing at hand, it took 28 s per board of 20 records
(2026-11-25, all 120 records `MATCH`).

**Which commit each record needs.** The records are of two series and of
method version 3 (the [records' README](../../records/README.md)):
- The records of commit `4032f80` (method version 3: the nRF5340 DK and
  the NUCLEO-H723ZG) have the test sources of the published tree: the
  command above builds them from the tree.
- The records of `6301058` (the first series), `04a2197` (the second
  series on the NUCLEO-G474RE, SAM D20 and the NUCLEO-G0B1RE's tables in
  RAM) and `40f1958` (the second series on the Pico 2 and the
  NUCLEO-G0B1RE's CRC unit) are of earlier commits; their ledger lines say
  that the tree builds them, and the same command takes them from it:

```sh
bash kinds/crc/bench/crcverify.sh records/crc/samd20/*.json
```

- The second series' configurations build like the first's; a table in
  RAM is moved by the build itself (`kinds/crc/bench/onecrc.py`), and the
  board's CRC unit is built only for the boards that have one
  (`kinds/crc/boards.txt`).
- Time, in our check with the libraries at hand: all 168 records of
  the ledger (then `records/rebuilt.json`) in 222 s (2026-11-25).

**Run it on your own board.**

```sh
kinds/crc/repeat.sh --check          # the tools, the image and the board
kinds/crc/repeat.sh                  # quick: up to three configurations of one bundle, two passes
kinds/crc/repeat.sh --level full     # every configuration of the board, two passes
kinds/crc/repeat.sh --board pico2    # choose the board when more than one is connected
```

It builds the images of this tree, writes a bundle to the board, runs its
images in two passes as our series did, makes records of your runs and
compares them with ours image by image, and packs everything into one
archive (below, "Send us your result"). Flash: the quick level writes one
bundle, the full level every bundle of the board (a bundle that is
already on the board is not written again). Time: the full level runs
what our series ran on one board; those runs, with the flash writes and
without the build, took from 33 minutes (NUCLEO-G474RE) to 3 h 40 min
(Raspberry Pi Pico 2) on 2026-11-24 (NUCLEO-G0B1RE 62 minutes, nRF5340 DK
88, NUCLEO-H723ZG 65, SAM D20 Xplained Pro 118; the
[series report](../../reports/2026-11-25-crc-first-series.md)); the quick
level on the Raspberry Pi Pico 2 took 34 minutes from a tree exported from
this repository (2026-11-25: fetching and building included, the bundle
already on the board, 48 runs; result "same as ours"). In such a tree (no
git history) it builds and runs in a copy of the sources under its result
directory (`src/<commit>`), so that its records name a commit that can be
rebuilt; your tree is not written to.

## The pools records

The records of the fixed-block memory pools (`records/pools/<board>/<adapter>.json`,
one per board and configuration, eight images each;
[`records/`](../../records/README.md)) are rebuilt with the kind's own
tool. It needs the toolchain image `verified-libs/toolchain:2026-11-13` and
fetches the libraries at their pins (`kinds/pools/libs.lock`).

**Rebuild, without a board.**

```sh
bash kinds/pools/bench/poolverify.sh records/pools/stm32g474/*.json
```

For each record it builds every image of the board from the sources of the
record's commit and compares, per image, the bytes in flash
(`image_sha256`), the address, the fixed part, the boot stub, the
toolchain, the layout of the image and the configuration's sizes: `MATCH`
or `DIFFERS`. It takes the sources from the tree you have by the record's
ledger (level 1). Some records of this kind
[do not rebuild from a release tree](#records-that-do-not-rebuild-from-a-release-tree).

**Run it on your own board.**

```sh
kinds/pools/repeat.sh --check          # the tools, the image and the board
kinds/pools/repeat.sh                  # quick: up to three configurations of one bundle, two passes
kinds/pools/repeat.sh --level full     # every configuration of the board, two passes
kinds/pools/repeat.sh --board pico2    # choose the board when more than one is connected
kinds/pools/repeat.sh --bundle 101     # quick, with the configurations of that bundle, not of the first
```

It works as the CRC kind's script:
- it builds the images of this tree;
- it reads the board's option registers without writing anything, because
  every pools record carries them (method version 3);
- it writes a bundle to the board and runs its images in two passes, as our
  series did;
- it makes records of your runs and compares them with ours image by image
  (`kinds/pools/bench/poolscompare.py`);
- it packs everything into one archive (below, "Send us your result").

On the Raspberry Pi Pico 2 the XIP cache replaces at random (RP2350
datasheet 4.4.1.2), so with the cache on the number of calls that miss
changes from run to run and our own two passes differ too; there the
comparison judges a cache-on mean outside 1 % by its fastest call, and says
how many means it judged so.

Flash: the quick level writes one bundle, the full level every bundle of the
board: nRF5340 DK 2, NUCLEO-G0B1RE 3, NUCLEO-G474RE 3, NUCLEO-H723ZG 2,
SAM D20 Xplained Pro 5, Raspberry Pi Pico 2 1. A bundle that is already on the
board is not written again. Time: a run took about 5.6 s on every board, and
our series took 20 to 25 minutes per board on 2026-11-26
([series report](../../reports/2026-11-26-pools-first-series.md)). The quick
level runs 48 of those runs, after the build. In a tree exported from this
repository (no git history), the script builds and runs in a copy of the sources
under its result directory (`src/<commit>`), so that its records name a
commit that can be rebuilt; your tree is not written to. It was run from such a
tree on a Raspberry Pi Pico 2 on 2026-11-26 (quick level, one bundle that was
already on the board, no flash write); its build step is tested
(`lab/tools/test-pools-repeat-export.sh`).

## The timers records

The records of the software timers (`records/timers-isr/<bundle>/<board>/<adapter>.json`, one per board and
configuration; [`records/`](../../records/README.md)) are the interrupt sweep of bundle 400. They are rebuilt and
repeated with the kind's own tools. They need the toolchain image `verified-libs/toolchain:2026-11-13` and fetch
the libraries at their pins (`kinds/timers/libs.lock`).

**Rebuild, without a board.**

```sh
bash kinds/timers/bench/timersverify.sh records/timers-isr/400/stm32g474/*.json
```

For each record it builds the record's bundle for its board from the sources of the record's commit and
compares the record's image: the bytes in flash (`image_sha256`) decide, and the image's address, the boot stub,
the bundle's number and checksum, the toolchain and the libraries' pins must be the record's: `MATCH` or
`DIFFERS`. It takes the sources from the tree you have by the record's ledger (level 1). Some records of this kind
[do not rebuild from a release tree](#records-that-do-not-rebuild-from-a-release-tree).

**Run it on your own board.**

```sh
kinds/timers/repeat.sh --check          # the tools, the image and the board
kinds/timers/repeat.sh                  # quick: five images at 1 pending alarm, the cache off and on
kinds/timers/repeat.sh --level full     # every image of the board, as our series
kinds/timers/repeat.sh --board pico2    # choose the board when more than one is connected
```

It works as the pools kind's script:
- it builds bundle 400 of this tree;
- it reads the board's option registers without writing anything;
- it writes the bundle, and our boot stub if the board does not have it, and runs the images;
- it makes records of your runs and compares them with ours (`kinds/timers/bench/timerscompare.py`);
- it packs everything into one archive (below, "Send us your result").

**What the comparison compares.** Per configuration and scenario (S1, S2):
- the class each cell has (within or outside the library's documentation, ours, our control);
- the sweep (how many alarms were pending);
- every judged verdict: passed or a finding within a library's documentation and for our reference, caught or
  not for our controls.

It does not compare what was observed outside a library's documentation: the library promises nothing there,
so an alarm lost in one run may not be lost in another. It shows both. Nor does it compare the trial counts
or the longest wait of an interrupt, which depend on the board and the run.

**Time and flash.**
- The quick level takes about a minute on five boards and about 40 minutes on the Raspberry Pi Pico 2.
- The full level takes what our series took on that board; the script prints it before it starts.
- On the Pico 2 the full level sweeps 1 pending alarm only, as our series there.
- Flash: at most two writes, the bundle (28 to 31 units of 4 KB) and our boot stub, each only if it is not on
  the board already.

## The Protocol Buffers records

The records of the Protocol Buffers kind (`records/protobuf/<board>/<adapter>.json`, one per board and
configuration; [`records/`](../../records/README.md)) are rebuilt with the kind's own tool. It needs the toolchain
image `verified-libs/toolchain:2026-11-29` (the image of 2026-11-13 with one layer: protoc, the Python protobuf
packages, the fuzzer and sanitizer runtime; its recipe is `toolchain/protobuf/Containerfile`), and it fetches the
libraries at their pins: the C, C++ and pbview sources of `kinds/protobuf/libs.lock`, the generators' Python packages
of `kinds/protobuf/pywheels.lock` (each checked by its sha256) and the Rust crates of `kinds/protobuf/rust/Cargo.lock`.

**Rebuild, without a board.**

```sh
bash kinds/protobuf/bench/protoverify.sh records/protobuf/stm32g474/pb_{micropb_cpp,nanopb,pbview,roo_pb}.json
```

For each record it builds the board's images from the sources of the record's commit, in the toolchain image the
record names, and compares: the toolchain, the libraries' pins, the generated code (its sha256: the generated code is
never committed, it is made again at every build), the board's inputs, the fixed part and the boot stub must be the
record's, and each of its eight images must be a rebuilt one (the bytes in flash, `image_sha256`, decide). The sizes
in the record must be the rebuilt ones. It prints `MATCH` or `DIFFERS` per record. It
takes the sources from the tree you have by the record's ledger (level 1).

**Run it on your own board.** There is no script for this kind yet that writes and runs the images on a board of
yours; the images are those of `kinds/protobuf/bench/pbbuild.sh`, run by `kinds/protobuf/bench/run-pb.py` as our
series ran them ([the bench's README](../../kinds/protobuf/bench/README.md)).

## The cryptographic primitives' records

The records of the cryptographic primitives lie under their library, a directory per configuration
(`libs/<library>/crypto/<unit>/configs/<id>/records/`): `crypto-<date>/<board>.json`, one per board with its eight
images, and `crypto-host-<date>/host.json`, the known answers on the host. The kind's own tools check them. They need the
toolchain image `verified-libs/toolchain:2026-12-02` (its recipe is `toolchain/i386/Containerfile`), and they fetch the
libraries at the pins of `kinds/crypto/libs.lock`.

**Rebuild, without a board.**

```sh
bash kinds/crypto/bench/cryptoverify.sh libs/bearssl/crypto/*/configs/*/records/crypto-2*/*.json
bash kinds/crypto/bench/cryptohostverify.sh libs/bearssl/crypto/*/configs/*/records/crypto-host-*/host.json
```

The first builds, for each record, the board's images and compares, per image, the bytes in flash (`image_sha256`), the
address, the fixed part, the boot stub, the toolchain and the layout. The second runs the configuration's known answers
on the host again and compares the sets, their counts and the verdict. Both print `MATCH` or `DIFFERS` per record. The
published test vectors are in `kinds/crypto/vectors/`, as published, but for NIST's files for AES-GCM (9.2 MB) and
AES-CCM (0.3 MB): the second command fetches them from NIST and checks their SHA-256 against `vectors.lock` there.

**Run it on your own board.** There is no script for this kind yet that writes and runs the images on a board of yours.

## 3. Rebuild the toolchain image

The image is built from [`toolchain/Containerfile`](../../toolchain/README.md):
a base image pinned by digest, Ubuntu packages from a dated snapshot, GenMC
at a pinned commit, and Rust archives checked against SHA-256 sums. On
2026-11-13 we rebuilt both images from the recipes with no cache, under
another name, and rebuilt the firmware of nine records in the rebuilt images
(benchmark, Rust set, multi-producer set and stress tests, on six boards):
all nine were byte-identical to the firmware that had run. The tool versions
the rebuilt image reports were the same as the original's.

On 2026-12-23 we built all four images from nothing, from a clone of the public repository and with the commands of
[level 1](#1-rebuild-the-firmware-without-a-board), and rebuilt a record of each kind in them: a benchmark and a stress
test of the ring buffers, and one record each of CRC, memory pools, software timers, Protocol Buffers and the
cryptographic primitives, all of the NUCLEO-G474RE. Every image had the bytes that had run on the board. The
cryptographic primitives' known answers on the host, run again in the new image, gave the same counts.

## Send us your result

If you have run a benchmark or a stress test on your own board, we would
like the record, whether it agrees with ours or not. `repeat.sh` packs all
of the following except what only you know (it asks for that in `info.txt`).
Mail it to contact@verified-libs.org with:

- the JSON record, unchanged (it carries the commit, flags and firmware hash);
- the output of `compare-records.py` (and, for a stress run, of
  `reference.py compare`) against our record;
- the board's name and the revision printed on it, and the debug probe and
  its firmware version;
- how the board was powered, and anything you changed (solder bridges,
  external clock, another probe).

A record from a board model we do not have is welcome too, if you add the
board layer (`firmware/common/<board>`) it was built with. We publish what
we receive only with your consent, and a result that disagrees with ours is
looked into before anything else. Results received are listed on
[Repeated by others](../../site/content/repeats.md).
