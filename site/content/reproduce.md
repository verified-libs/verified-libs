# Reproduce our results

Rebuild the firmware behind our benchmark numbers and compare it byte for byte, without a board, or run the same
benchmarks and stress tests on your own Cortex-M board. This command checks speed records of the ring buffers on one
board, the NUCLEO-G474RE:

```sh
bash firmware/nrf5340-rb-bench/oneverify.sh records/bench-v2/stm32g474/*.json
```

You need Linux, Podman, `jq`, Python 3, a clone of the public repository (run the command at its top) and
[the toolchain image](#3-rebuild-the-toolchain-image). It takes about two minutes per board, the first one longer, since
the pinned libraries are fetched. It prints `MATCH` or `DIFFERS` for each record, with notes below. For a CRC record (its
last note is left out):

```
samd20/adapter_etl_crc8_t256_ram: MATCH
  8 images  (this tree, records made at 04a2197a9bf1, verified-libs/toolchain:2026-11-13)
  note: the ELF file differs at placements [0, 4, 8, 12, 16, 20, 24, 28]; the flash bytes are the same, and they decide
```

The exit code is 0 when every record matched, 1 when one differs, and 2 when one could not be checked. Some records say
`DIFFERS` because they need an older version of our tools: [which ones, and how to rebuild
them](#records-that-do-not-rebuild-from-a-release-tree).

<span id="all-the-checks"></span>Every number on this site comes from such a record: a JSON file that names the source
commit, the toolchain image, the compiler flags, the pinned library commits and the SHA-256 of the firmware that ran
(`fw_sha256`). They are in [`records/`](../../records/README.md) and under their library in `libs/`.

## <span id="3-rebuild-the-toolchain-image"></span>Rebuild the toolchain image

Every record names the image its firmware was built in. For ring buffers, CRC, memory pools and software timers, build two
images, in a clone of the public repository, at its top:

```sh
# 2026-11-05: compilers, GenMC, CBMC, Rust
podman build -t verified-libs/toolchain:2026-11-05 -f toolchain/Containerfile toolchain

# 2026-11-13: ring buffers, CRC, pools and timers
mkdir -p ../images/rust ../images/wheels
curl -f --fail-early "https://static.rust-lang.org/dist/2026-10-15/rust-std-1.99.1-{thumbv7em,thumbv8m.main}-none-eabi.tar.xz" -o "../images/rust/rust-std-1.99.1-#1-none-eabi.tar.xz"
podman build -t verified-libs/toolchain:2026-11-13 -f toolchain/rust-targets/Containerfile ../images/rust
```

They take about 8 GB of disk.

<details markdown="1">
<summary><h3 id="two-more-images">Two more images: Protocol Buffers and cryptographic primitives</h3></summary>

Each is built on top of the one before. Protocol Buffers need the first of these two, the cryptographic primitives both:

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

```sh
# 2026-12-02: cryptographic primitives
podman build -t verified-libs/toolchain:2026-12-02 -f toolchain/i386/Containerfile toolchain/i386
```

All four take about 10 GB of disk and download about 1.5 GB, most of it for the first. Built from nothing on 2026-12-23, at
about 1 MB/s, they took 36 minutes.

</details>

The [recipes](../../toolchain/README.md) pin the base image by digest, the Ubuntu packages by a dated snapshot, GenMC by
commit and the Rust archives by SHA-256. We rebuilt all four from nothing on 2026-12-23, from a public clone with these
commands: a benchmark and a stress test of the ring buffers and one record of each other kind had the bytes that had run.

## <span id="1-rebuild-the-firmware-without-a-board"></span>Rebuild the firmware, without a board

Each command fetches the libraries at their pins (`libs.lock` of each kind), builds the images and compares the bytes in
flash (`image_sha256`) and the boot stub, and, depending on the kind, the toolchain, the libraries' pins and the sizes. The
examples take the NUCLEO-G474RE's records; the other boards' directories lie beside them.

### Ring buffers: speed

The command is [above](#reproduce-our-results). The nRF5340 DK's images include one of Nordic's nRF5 SDK, which we may not
redistribute: download the zip that `firmware/nrf5340-rb-bench/nrf5-sdk.lock` names and put `NRF5_SDK=path/to/the/zip` in
front of the command.

### Ring buffers: stress tests

```sh
VL_TREE=1 bash lab/tools/verify-build.sh \
    libs/deaod-spsc-queue/rb/deaod-spsc-queue/configs/deaod-spsc-queue/records/overnight-20261212T181843Z/stm32g474-rb-stress-single-20261212T181932Z.json
```

It compares the whole firmware's SHA-256 with the record's `fw_sha256`. Where only the ELF file around the image differs,
the bytes in flash decide. Some records need [an older version of our tools](#an-older-record-of-a-stress-test). Those under
`records/stress/` are an archived series, built from the repository's history, so clone it without `--depth`:

```sh
bash lab/tools/verify-build.sh records/stress/stm32g474-rb-stress-*.json
```

### <span id="the-crc-records"></span>CRC

```sh
bash kinds/crc/bench/crcverify.sh records/crc/stm32g474/*.json
```

The boards' own CRC units have no ledger line: [what the script says of them](#records-that-cannot-be-checked).

### <span id="the-pools-records"></span>Memory pools

```sh
bash kinds/pools/bench/poolverify.sh records/pools/stm32g474/*.json
```

### <span id="the-timers-records"></span>Software timers

```sh
bash kinds/timers/bench/timersverify.sh records/timers-isr/400/stm32g474/*.json
```

### <span id="the-protocol-buffers-records"></span>Protocol Buffers

```sh
bash kinds/protobuf/bench/protoverify.sh records/protobuf/stm32g474/pb_{micropb_cpp,nanopb,pbview,roo_pb}.json
```

It also makes the generated code again and compares it. It fetches the generators' Python packages
(`kinds/protobuf/pywheels.lock`, each checked by its sha256) and the Rust crates of `kinds/protobuf/rust/Cargo.lock`.

### <span id="the-cryptographic-primitives-records"></span>Cryptographic primitives

The first command rebuilds the images. The second runs the known answers again on the host and compares the sets, their
counts and the verdict:

```sh
bash kinds/crypto/bench/cryptoverify.sh libs/bearssl/crypto/*/configs/*/records/crypto-2*/*.json
bash kinds/crypto/bench/cryptohostverify.sh libs/bearssl/crypto/*/configs/*/records/crypto-host-*/host.json
```

The second also fetches NIST's files for AES-GCM (9.2 MB) and AES-CCM (0.3 MB) and checks their SHA-256 against
`kinds/crypto/vectors/vectors.lock`. The other test vectors are in that directory.

## <span id="2-run-it-on-your-own-board"></span>Run it on your own board

Only the six board models of the [method page](../../site/content/method.md#hardware) give numbers that can be compared
with ours: the counts are cycles of a particular core, flash and bus. Connect the board by its debug USB port, the Pico 2
through the Raspberry Pi Debug Probe. No extra probe is needed. For the ring buffers:

```sh
./repeat.sh --check            # the tools, the image and the board
./repeat.sh                    # quick: a few benchmark configurations and two stress modes, 15-25 minutes
./repeat.sh --level full       # every benchmark configuration, twice, and every stress mode, 2-4 hours
```

<span id="with-one-command"></span>It builds the firmware, runs it, compares your record with ours and packs everything into
one archive to [send us](#send-us-your-result). It needs Linux, git, Podman, `jq`, Python 3, `probe-rs` 0.32 with its udev
rules (OpenOCD 0.12 for the SAM D20 Xplained Pro) and the toolchain image (`./repeat.sh --build-image` builds it).

| Option | What it does |
|---|---|
| `--board` | chooses the board when several are connected |
| `--only bench`, `--only stress` | runs one of the two |
| `--nrf5-sdk PATH` | Nordic's nRF5 SDK zip, which the nRF5340 DK's benchmark needs and we may not redistribute (`firmware/nrf5340-rb-bench/nrf5-sdk.lock` names the file and its checksum) |

Three other kinds have a script of their own, with the same `--check`, `--level full` and `--board`. `--help` lists the
options, the times and the flash writes:

| Kind | Script | Quick level |
|---|---|---|
| CRC | `kinds/crc/repeat.sh` | up to three configurations of one bundle, two passes; 34 minutes on the Pico 2 |
| Memory pools | `kinds/pools/repeat.sh` | the same, 48 runs of about 5.6 s; `--bundle 101` takes that bundle's configurations |
| Software timers | `kinds/timers/repeat.sh` | five images with 1 pending alarm; about a minute, on the Pico 2 about 40 minutes |

Protocol Buffers and the cryptographic primitives have no such script. For Protocol Buffers the bench's
[README](../../kinds/protobuf/bench/README.md) says how our series builds and runs the images.

The nRF5340 DK's debug port can be locked after a power-on: [how to recover the
board](#the-nrf5340-dk-after-a-power-on).

<details markdown="1">
<summary><h3 id="what-the-full-level-takes">What the full level takes</h3></summary>

Each stress test writes the board's flash once, and so does each benchmark bundle. The quick level of the ring buffers runs
up to six configurations of one bundle (one write), the full level every bundle of the board:

| Board | Benchmark: bundles | CRC: time of our series | Pools: bundles |
|---|---|---|---|
| nRF5340 DK | 5 | 88 minutes | 2 |
| NUCLEO-G0B1RE | 9 | 62 minutes | 3 |
| NUCLEO-G474RE | 9 | 33 minutes | 3 |
| NUCLEO-H723ZG | 5 | 65 minutes | 2 |
| SAM D20 Xplained Pro | 18 | 118 minutes | 5 |
| Raspberry Pi Pico 2 | 2 | 3 h 40 min | 1 |

The CRC times are of 2026-11-24, with the flash writes and without the build
([series report](../../reports/2026-11-25-crc-first-series.md)). The CRC and pools scripts do not write a bundle that is
already on the board. The timers' script writes at most twice: the bundle (28 to 31 units of 4 KB) and our boot stub.

</details>

<details markdown="1">
<summary><h3 id="what-the-scripts-compare">What the scripts compare</h3></summary>

- **Ring buffers:** the benchmark image by image and mean by mean, the stress test library by library against our night
  campaign. Each stress test is built from the source at the commit of our record, the benchmark from the tree as it is.
  For most of our records that gives the same images byte for byte; [which are the
  exception](#records-that-do-not-rebuild-from-a-release-tree).
- **CRC, pools:** image by image. On the Raspberry Pi Pico 2 the XIP cache replaces at random (RP2350 datasheet 4.4.1.2), so
  with the cache on our own two passes differ too. There the pools' script judges a mean outside 1 % by its fastest call,
  and says how many it judged so.
- **Timers:** per configuration and scenario (S1, S2) the class of each cell, the sweep and every judged verdict. What was
  observed outside a library's documentation is shown for both, not compared: an alarm lost in one run may not be lost in
  another. Nor are trial counts and the longest wait. On the Pico 2 the sweep is of 1 pending alarm only, as in our series.

In a tree without git history the kinds' scripts build and run in a copy under the result directory (`src/<commit>`), so
that the records name a commit that can be rebuilt.

</details>

<details markdown="1">
<summary><h3 id="step-by-step">Step by step</h3></summary>

```sh
cd firmware/nrf5340-rb-bench
BUNDLE=0 bash onebuild.sh table stm32g474            # the images of bundle 0 (fetches the pinned libraries, once)
python3 run-one.py stm32g474 $HOME/my-runs/g474 --bundle 0 --flash --passes 1 \
    --adapter adapter_lwrb                             # one flash write, 8 runs, about a minute
python3 onerecords.py --out $HOME/my-records $HOME/my-runs/g474
cd ../..
lab/tools/compare-records.py records/bench-v2/stm32g474 $HOME/my-records/stm32g474
```

With more than one probe connected, set `PROBE=VID:PID:SERIAL`. The board is one of `nrf5340`, `stm32g0b1`, `stm32g474`,
`stm32h723`, `samd20`, `rp2350`. Without `BUNDLE` and `--bundle` every bundle of the board is built and run, without
`--adapter` every configuration in them. `onerecords.py` makes a record only of a whole configuration, whose eight
placements can lie in two bundles, and names those it leaves out. Our records hold two passes (`--passes 2`).

`compare-records.py` first says, image by image, whether your firmware is the same as ours, then compares every mean of
every placement, with a tolerance of 1 % (`--tol` changes it). If your firmware differs (another commit, compiler or flag),
a difference in speed says nothing about the lab: moving code by a few bytes can change a mean by several percent.

The stress tests:

```sh
cd firmware/nrf5340-rb-stress
BOARD=stm32g474 OUTDIR=$HOME/my-runs bash run.sh single     # also: block, dma, sweep, sweep-block, sweep-dma
cd ../rb-mp-stress                                         # two interrupts: several producers or consumers
BOARD=stm32g474 OUTDIR=$HOME/my-runs bash run.sh mpsc       # also: spmc; smp-mpsc, smp-spmc on the Pico 2
```

Their timing is random, so counts are not compared, only the verdict per configuration: the negative control and the
mutants must show errors, and a library that showed none in our record should show none in yours. `run.sh` exits 0 only if
that holds. A short run can miss a rare defect, so compare runs of similar length: short reference runs are in
[`records/stress/`](../../records/README.md).

The comparison page's stress counts come from night campaigns of many runs, summed per board and mode under each
configuration's records. Join a board's summaries and compare a run of yours with them:

```sh
python3 firmware/nrf5340-rb-stress/reference.py merge $HOME/my-runs/reference-nucleo-g474re.json \
    libs/*/rb/*/configs/*/records/campaign-20261122/nucleo-g474re.json
python3 firmware/nrf5340-rb-stress/reference.py compare \
    $HOME/my-runs/reference-nucleo-g474re.json $HOME/my-runs/stm32g474-rb-stress-single-<time>.json
```

It marks a library NEW if it showed errors, or did not finish, where none of our runs of that mode did.

</details>

## Send us your result

We would like the record of any run on your own board, whether it agrees with ours or not. We have one specimen of each
board; whether a second one agrees to 1 % is what we would like to learn from you. Mail the archive of `repeat.sh`, with what
its `info.txt` asks for, to contact@verified-libs.org. Without the script, send:

- the JSON record, unchanged;
- the output of `compare-records.py` (and, for a stress run, of `reference.py compare`) against our record;
- the board's name and the revision printed on it, and the debug probe and its firmware version;
- how the board was powered, and anything you changed (solder bridges, external clock, another probe).

A record from a board model we do not have is welcome too, as a board of its own, if you add the board layer
(`firmware/common/<board>`) it was built with. We publish what we receive only with your consent, and look into a result that
disagrees with ours before anything else. Results received are listed on [Repeated by
others](../../site/content/repeats.md).

## When something does not match

<details markdown="1">
<summary><h3 id="records-that-do-not-rebuild-from-a-release-tree">Records that do not rebuild from a release tree</h3></summary>

For some records the script says `DIFFERS` in a release tree. The measurements stand: each of these records rebuilds byte
for byte with the version of our tools and the commit of the library's branch that its ledger line names. There are three
reasons:

- The compiler flag `-ffreestanding`. Our tools now build the C libraries without it ([toolchain](method.md#toolchain)):
  the cryptographic ones from v1.21.41 on, the ring buffers and the pools from v1.21.42 on. Some images changed a little,
  and these records are from before: lwrb, FreeRTOS' stream buffer, ThreadX's block pool and pool-allocator on all six
  boards; pxq on the four boards that are not a Cortex-M0+; and on the two that are,
  RT-Thread's ring buffer and the SHA-256, ChaCha20-Poly1305 and AES-GCM records of the cryptographic C libraries except
  tiny-crypto-c.
- Some Rust configurations: bbqueue, heapless and atomic-pool among the pools, rtic-time, and
  embassy-time on the NUCLEO-G474RE and the NUCLEO-H723ZG. They were measured when the Rust adapters of a kind were built
  together as one crate; each library now has its own.
- An older record of a library that has been measured again. The release tree builds what was measured last.

The note under the record says what to do:

1. It prints a command (`git worktree add ... check-lib.sh ...`). Run it as it stands: it rebuilds all the library's
   records with the version of our tools that the library last passed its checks on, and its last line counts them. A
   record that "stays at its earlier tag" needs the second way; `results.tsv` in the directory the line names has each
   record by name.
2. It names this section. Then the record needs an older version. In the record's last `MATCH` line in
   `records/ledger/libs/<library>/<kind>/<unit>.tsv` the fourth column is the commit of the library's branch and the fifth
   the version of our tools, whose commit is in this table:

| Tools version | Commit | Needed for older records of |
|---|---|---|
| tools-v1.2 | `56303ef785ba` | bbqueue, rtic-time, atomic-pool |
| tools-v1.18.1 | `7ae97bab1d30` | bbqueue, rtic-time, atomic-pool, heapless, embassy |
| tools-v1.19.0 | `c0ab5766c421` | ThreadX, CRC++ |
| tools-v1.20.0 | `11cdbf8c6d8b` | micoring, QuantumLeaps LFRB, RIOT, pxq, RT-Thread |
| tools-v1.21.2 | `9e3f94880919` | lwrb |
| tools-v1.21.7 | `7efdc3c1d5eb` | ThreadX |
| tools-v1.21.34 | `2b15ffd4e93e` | amosnier's sha-2, WjCryptLib |
| tools-v1.21.36 | `6e1a23e849f6` | micoring |
| tools-v1.21.37 | `762a6cfa02c4` | chachapoly, Monocypher |
| tools-v1.21.38 | `cb29c2f749b2` | ChaChaSlide |
| tools-v1.21.40 | `569541fe9361` | tiny-crypto-c, BearSSL, microcrypt, wolfCrypt, Cifra, Mbed TLS, aes_dust |

In a clone of the public repository, for micoring's record of 2026-12-22 on the NUCLEO-G474RE:

```sh
tools=6e1a23e849f6 lib=micoring commit=810e3d384520
mkdir -p ../old/tools ../old/lib
git archive $tools | tar -x -C ../old/tools
git archive $commit libs/$lib | tar -x -C ../old/lib
python3 -I ../old/tools/lab/tools/model/join.py ../old/tree ../old/tools ../old/lib
cd ../old/tree
VL_TREE=1 bash firmware/nrf5340-rb-bench/oneverify.sh \
    "$PWD"/../lib/libs/micoring/rb/micoring/configs/micoring-default-single-context/records/bench-v2-2026-12-22/stm32g474.json
```

It prints, all on one line as the scripts of that version did:

```
bench-v2-2026-12-22/stm32g474: MATCH  8 images  (this tree, records made at 37da5e081418, verified-libs/toolchain:2026-11-13); ELF file differs at placements [0, 4, 8, 12, 16, 20, 24, 28] (flash bytes the same)
```

For the other kinds the script is the one its section names. A record whose ledger path begins with `records/` lies in the
library's branch under `libs/<library>/<kind>/<unit>/files/`.

</details>

<details markdown="1">
<summary><h3 id="an-older-record-of-a-stress-test">An older record of a stress test</h3></summary>

Where the last `MATCH` line of a stress test's record names an older version of the tools than its library's line in
`RELEASE`, take the row of its library and version:

| Library | Version of the tools | Commit of the tools | Commit of the library |
|---|---|---|---|
| freertos-kernel | tools-v1.10.4 | `9564d15baa17` | `97fc2beafd95` |
| heapless | tools-v1.10.4 | `9564d15baa17` | `8eff893a551d` |
| heapless | tools-v1.18.1 | `7ae97bab1d30` | `fd834ddbfaad` |
| lwrb | tools-v1.10.4 | `9564d15baa17` | `c35e8c83370a` |
| pxq-ringbuffer-cortex | tools-v1.10.4 | `9564d15baa17` | `5dc6fafcdd8b` |

and put it into the first line, and the record's path into the second. `../older` must not be there from another row:

```sh
lib=lwrb tools=9564d15baa17 commit=c35e8c83370a
record=libs/lwrb/rb/lwrb/configs/lwrb-primask-lock/records/mp-campaign-20261211T163223Z/samd20-rb-mp-stress-mpmc-perlib-cov-aim0w160-norec-20261211T164751Z.json
mkdir -p ../older/tools ../older/lib
git archive $tools | tar -x -C ../older/tools
git archive $commit libs/$lib | tar -x -C ../older/lib
python3 -I lab/tools/model/join.py ../older/tree ../older/tools ../older/lib
git archive c0ab5766c421 firmware/common/bundle.py firmware/nrf5340-rb-stress/run.sh \
    firmware/rb-mp-stress/run.sh | tar -x -C ../older/tree
VL_REPO=$(realpath ../older/tree) VL_TREE=1 bash lab/tools/verify-build.sh $record
```

Three build files, from commit `c0ab5766c421`, are newer than the record: they can place an image at the address the
record names. What the rebuilt image puts in flash must still be the record's, byte for byte and at the same address.
`VL_REPO` is the tree to build from; without it, the script takes the one it lies in.

</details>

<details markdown="1">
<summary><h3 id="the-notes-under-a-record">The notes under a record</h3></summary>

A note never decides: the bytes in flash, the address and the record's own pins do. It says that the ELF file around the
image differs, that the bundle or the pins of other libraries in this tree are not the record's, or which sources the script
took (the "ground").

The commit a record names is in our working repository, not in the public one. Its ledger says which sources build its
images: `records/ledger/libs/<library>/<kind>/<unit>.tsv`, one line for each time a check built the record again, with the
image's checksum, the commit of the library's branch, the tools version and `MATCH` or `DIFFERS`
([change log](changes.md#log-2026-12-08-branches)). The ground is one of:

```
  note: ground: ledger: MATCH at <library commit> (tools-vX.Y)
  note: ground: proof of tools-vX.Z: MATCH for this record; the library stands on tools-vX.Y: lib <library> at <commit> rebuilds it exactly
  note: ground: ledger: MATCH at <library commit> (tools-vX.Y); this tree's tools are tools-vX.Z, which the library has not taken: the record's own check, at the library's commit: <command>
  note: ground: ledger: MATCH at <library commit> (tools-vX.Y), an older version of the tools than the library now stands on: this tree may build other bytes; how to rebuild it with that version: site/content/reproduce.md, "Records that do not rebuild from a release tree"
```

| Note | The record last matched |
|---|---|
| first | at the tree's tools version (the `tools` line of `RELEASE` at the root of the tree) |
| second | at an older version, but the proof of the tree's version (`lab/tools/model/proofs/<version>.tsv`, which built every record with those tools) says `MATCH` too |
| third | at an older version, and the tree's version has no proof; the command runs `lab/tools/model/check-lib.sh` in a worktree of the library's commit, with the library's own version of the tools |
| fourth | at an older version than the library now stands on ([how to rebuild it](#records-that-do-not-rebuild-from-a-release-tree)) |

In all four cases the script builds from the tree you have and compares. Run it from the top of a release tree, or of a
library's branch with the record at its path under `libs/` (the script first joins the branch with its tools into a
temporary tree).

</details>

<details markdown="1">
<summary><h3 id="records-that-cannot-be-checked">Records that cannot be checked</h3></summary>

The exit code is 2 for each of these:

- `this tree is not known to rebuild it`: no ledger line says `MATCH`. The script stops for that record and names the
  library's commit to check it at. Our own reference and test configurations (the reference pools and timers, the boards'
  CRC units, and the deliberately wrong ones that show that a test can fail) belong to no library and have no ledger line. For
  these it goes on with the other records.
- `nothing to compare`: the record holds no result for its board, of a configuration that this tree leaves out there.
- A record whose commit is `unknown` or ends in `+dirty` was made from uncommitted changes. The comparison page uses none.

Records made with ST's compilers (`COMPILER=st-gcc`, `st-clang`) need ST's own installer, which we may not redistribute.
They are not on the comparison page.

</details>

<details markdown="1">
<summary><h3 id="an-archived-series">An archived series</h3></summary>

A series in [`records/archived.json`](../../records/README.md) is checked at its own public commit, not against the tree at
hand: clone the public repository with its history, check out the entry's `public_commit` and run the same command there on
the series' records. The nRF5340 DK's and the NUCLEO-H723ZG's records from before method version 3 are such series; the
results pages link them under each board.

</details>

<details markdown="1">
<summary><h3 id="the-nrf5340-dk-after-a-power-on">The nRF5340 DK after a power-on</h3></summary>

The application core's debug port opens only when UICR.APPROTECT is Unprotected and firmware writes
CTRL-AP.APPROTECT.DISABLE after each reset (nRF5340 Product Specification v1.6, §8.2 "Access port protection"). With a bundle
of method version 3 on the board, such as this tree's, our boot stub does that at every boot, and the board stays reachable
([shown on 2026-11-26](../../reports/2026-11-26-method-version-3-reruns.md#the-watched-power-on-of-the-nrf5340-dk-passed)).
An older bundle (the archived series) does not: after a power-on the port is locked, and a write or a run fails.

We recovered a locked board on 2026-11-25 with one command of probe-rs 0.32.0. It erases the application core's flash and
UICR (CTRL-AP ERASEALL), our bundles included; the network core is not touched:

```sh
probe-rs read --chip nRF5340_xxAA_APPONLY --allow-erase-all b32 0x00FF8000 1
```

probe-rs then writes UICR.APPROTECT and UICR.SECUREAPPROTECT to 0x50FA50FA (Unprotected) itself, and the command reads back
0x50FA50FA. With no reset and no power-on in between, write the bundle and run as usual: each image opens the port when it
starts, and it stays open until the next power-on.

</details>
