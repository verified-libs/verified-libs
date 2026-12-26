# Reproduce our results

Rebuild the firmware behind our benchmark numbers and compare it byte for byte, without a board, or run the same
benchmarks and stress tests on your own Cortex-M board. This command checks speed records of the ring buffers on one
board, the NUCLEO-G474RE:

```sh
bash firmware/nrf5340-rb-bench/oneverify.sh records/bench-v2/stm32g474/*.json
```

You need Linux, Podman, `jq`, Python 3, a clone of the public repository (run the command at its top) and
[the toolchain image](#3-rebuild-the-toolchain-image), but no board. It takes about two minutes per board, the first one
longer, since the pinned libraries are fetched.

It prints each record's name and `MATCH` or `DIFFERS`, with details and notes indented below. For a CRC record (its last
note is left out):

```
samd20/adapter_etl_crc8_t256_ram: MATCH
  8 images  (this tree, records made at 04a2197a9bf1, verified-libs/toolchain:2026-11-13)
  note: the ELF file differs at placements [0, 4, 8, 12, 16, 20, 24, 28]; the flash bytes are the same, and they decide
```

The exit code is 0 when every record matched, 1 when one differs, and 2 when one could not be checked. Some records say
`DIFFERS` because they need an older version of our tools: [which ones, and how to rebuild
them](#records-that-do-not-rebuild-from-a-release-tree).

## All the checks

| Check | What you need | Time | What it shows |
|---|---|---|---|
| Rebuild the firmware: [ring buffers](#1-rebuild-the-firmware-without-a-board), [CRC](#the-crc-records), [memory pools](#the-pools-records), [software timers](#the-timers-records), [Protocol Buffers](#the-protocol-buffers-records), [cryptographic primitives](#the-cryptographic-primitives-records) | Linux, Podman, no board | ring buffers: about 2 minutes per board | The firmware we ran is what the named commit builds |
| [Rebuild the toolchain image](#3-rebuild-the-toolchain-image) | Podman | 36 minutes for all four images (2026-12-23) | The compilers are what the recipe says, not something we changed |
| [Run it on your own board](#2-run-it-on-your-own-board) | One of the six boards | 15 to 25 minutes, in full 2 to 4 hours | Your board gives the same cycle counts and the same test verdicts |

Every number on this site comes from a result record: a JSON file that names the source commit, the toolchain image, the
compiler flags, the pinned library commits and the SHA-256 of the firmware that ran (`fw_sha256`). The records behind the
[comparison](../../site/content/compare.html) are in [`records/`](../../records/README.md) and under their library in
`libs/`.

## <span id="3-rebuild-the-toolchain-image"></span>Rebuild the toolchain image

Every record names the image its firmware was built in. There are four, each built on top of the one before:

| To rebuild the records of | Build the images |
|---|---|
| ring buffers, CRC, memory pools, software timers | 2026-11-05 and 2026-11-13 |
| Protocol Buffers | these two and 2026-11-29 |
| cryptographic primitives | all four |

The first two take about 8 GB of disk, all four about 10 GB. All four download about 1.5 GB, most of it for the first.
Built from nothing on 2026-12-23, at about 1 MB/s, they took 36 minutes, 32 of them for the first.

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

[`toolchain/Containerfile`](../../toolchain/README.md) pins the base image by digest, the Ubuntu packages by a dated
snapshot, GenMC by commit and the Rust archives by SHA-256. We rebuilt the images twice, and records in them:

| Date | Images | Records | Result |
|---|---|---|---|
| 2026-11-13 | both of that time, with no cache, under another name | nine: benchmark, Rust set, multi-producer set and stress tests, on six boards | all nine byte-identical to the firmware that had run; the images reported the same tool versions |
| 2026-12-23 | all four, from nothing, from a clone of the public repository, with the commands above | of the NUCLEO-G474RE: a benchmark and a stress test of the ring buffers, one record of each other kind | every firmware image had the bytes that had run; the cryptographic primitives' known answers on the host gave the same counts |

## <span id="1-rebuild-the-firmware-without-a-board"></span>Rebuild the firmware, without a board

None of these checks needs a board. The scripts fetch the libraries at their pins (`libs.lock` of each kind). They
compare the bytes in flash (`image_sha256`), and:

| Records of | Also compared |
|---|---|
| ring buffers, speed | the fixed part and the boot stub |
| CRC, cryptographic primitives | the address, the fixed part, the boot stub, the toolchain and the layout |
| memory pools | the same, and the configuration's sizes |
| software timers | the address, the boot stub, the bundle's number and checksum, the toolchain and the libraries' pins |
| Protocol Buffers | the toolchain, the libraries' pins, the generated code (its sha256; it is made again at every build), the board's inputs, the fixed part, the boot stub and the sizes |

Which sources a script takes for a record is [noted under it](#the-notes-under-a-record).

<details markdown="1">
<summary><h3 id="ring-buffers-speed">Ring buffers: speed</h3></summary>

The command is [above](#reproduce-our-results). It builds every image of the board and compares the eight of each record.

The nRF5340 DK's images include one of Nordic's nRF5 SDK, which we may not redistribute. Download the zip that
`firmware/nrf5340-rb-bench/nrf5-sdk.lock` names and give it as `NRF5_SDK=path/to/the/zip` in front of the command.

</details>

<details markdown="1">
<summary><h3 id="ring-buffers-stress-tests">Ring buffers: stress tests</h3></summary>

`verify-build.sh` builds the firmware with the record's settings in the image the record names, and compares its SHA-256
with the record's `fw_sha256`. Where only the ELF file around the image differs, the bytes in flash decide.

The records under `records/stress/` are of an archived series. Their sources come from the public repository's history,
so clone it without `--depth`:

```sh
bash lab/tools/verify-build.sh records/stress/stm32g474-rb-stress-*.json
```

Those under a library, `libs/<library>/rb/<unit>/configs/<id>/records/`, are rebuilt from the tree you have:

```sh
VL_TREE=1 bash lab/tools/verify-build.sh \
    libs/deaod-spsc-queue/rb/deaod-spsc-queue/configs/deaod-spsc-queue/records/overnight-20261212T181843Z/stm32g474-rb-stress-single-20261212T181932Z.json
```

Some need [an older version of our tools](#an-older-record-of-a-stress-test).

</details>

<details markdown="1">
<summary><h2 id="the-crc-records">The CRC records</h2></summary>

`records/crc/<board>/<adapter>.json`, one per board and configuration, eight images each
([`records/`](../../records/README.md)). Rebuild them, without a board:

```sh
bash kinds/crc/bench/crcverify.sh records/crc/stm32g474/*.json
```

On 2026-11-25 all 120 records of the first series were `MATCH`. A board's 20 records took 28 s with nothing at hand, and
16 s (on 6 CPUs) with the libraries at hand; all 168 records then in the ledger took 222 s that way.

The records are of four commits; the command takes the sources of each from the tree you have:

| Commit | Records |
|---|---|
| `6301058` | the first series |
| `04a2197` | the second series: NUCLEO-G474RE, SAM D20, the NUCLEO-G0B1RE's tables in RAM |
| `40f1958` | the second series: Pico 2, the NUCLEO-G0B1RE's CRC unit |
| `4032f80` | method version 3: nRF5340 DK and NUCLEO-H723ZG |

The records of the boards' CRC units have no ledger line: [what the script says of
them](#records-that-cannot-be-checked).

Run them on your own board:

```sh
kinds/crc/repeat.sh --check          # the tools, the image and the board
kinds/crc/repeat.sh                  # quick: up to three configurations of one bundle, two passes
kinds/crc/repeat.sh --level full     # every configuration of the board, two passes
kinds/crc/repeat.sh --board pico2    # choose the board when more than one is connected
```

It builds the images of this tree, writes a bundle to the board, runs its images in two passes as our series did,
compares your records with ours image by image and packs everything into one archive to [send us](#send-us-your-result).

The quick level writes one bundle, the full level [every bundle of the board](#what-the-full-level-takes). On the Raspberry
Pi Pico 2 the quick level took 34 minutes on 2026-11-25: 48 runs, fetching and building included, the bundle already on the
board, result "same as ours".

In a tree without git history the script builds and runs in a copy under its result directory (`src/<commit>`), so that
its records name a commit that can be rebuilt. Your tree is not written to.

</details>

<details markdown="1">
<summary><h2 id="the-pools-records">The pools records</h2></summary>

The fixed-block memory pools: `records/pools/<board>/<adapter>.json`, one per board and configuration, eight images each
([`records/`](../../records/README.md)). Rebuild them, without a board:

```sh
bash kinds/pools/bench/poolverify.sh records/pools/stm32g474/*.json
```

Some records of this kind [do not rebuild from a release tree](#records-that-do-not-rebuild-from-a-release-tree).

Run them on your own board:

```sh
kinds/pools/repeat.sh --check          # the tools, the image and the board
kinds/pools/repeat.sh                  # quick: up to three configurations of one bundle, two passes
kinds/pools/repeat.sh --level full     # every configuration of the board, two passes
kinds/pools/repeat.sh --board pico2    # choose the board when more than one is connected
kinds/pools/repeat.sh --bundle 101     # quick, with the configurations of that bundle, not of the first
```

It works as the CRC kind's script, and first reads the board's option registers, without writing anything.

The quick level writes one bundle and makes 48 runs, the full level writes
[every bundle of the board](#what-the-full-level-takes). A run took about 5.6 s on every board, our series 20 to 25
minutes per board on 2026-11-26 ([series report](../../reports/2026-11-26-pools-first-series.md)). From a tree without git
history the script was run on 2026-11-26: the quick level on a Raspberry Pi Pico 2, the bundle already on the board.

On the Raspberry Pi Pico 2 the XIP cache replaces at random (RP2350 datasheet 4.4.1.2). With the cache on, the number of
calls that miss changes from run to run, and our own two passes differ too. There a mean outside 1 % is judged by its
fastest call, and the comparison says how many means it judged so.

</details>

<details markdown="1">
<summary><h2 id="the-timers-records">The timers records</h2></summary>

The software timers: `records/timers-isr/<bundle>/<board>/<adapter>.json`, one per board and configuration, the interrupt
sweep of bundle 400 ([`records/`](../../records/README.md)). Rebuild them, without a board:

```sh
bash kinds/timers/bench/timersverify.sh records/timers-isr/400/stm32g474/*.json
```

Some records of this kind [do not rebuild from a release tree](#records-that-do-not-rebuild-from-a-release-tree).

Run them on your own board:

```sh
kinds/timers/repeat.sh --check          # the tools, the image and the board
kinds/timers/repeat.sh                  # quick: five images at 1 pending alarm, the cache off and on
kinds/timers/repeat.sh --level full     # every image of the board, as our series
kinds/timers/repeat.sh --board pico2    # choose the board when more than one is connected
```

It works as the pools kind's script. The quick level takes about a minute on five boards and about 40 minutes on the
Raspberry Pi Pico 2. The full level takes what our series took on that board, which the script prints before it starts; on
the Pico 2 it sweeps 1 pending alarm only, as our series there. Flash: at most two writes, the bundle (28 to 31 units of
4 KB) and our boot stub, each only if it is not on the board already.

Per configuration and scenario (S1, S2) `kinds/timers/bench/timerscompare.py` compares:

- the class of each cell (within or outside the library's documentation, ours, our control);
- the sweep (how many alarms were pending);
- every judged verdict: passed or a finding within a library's documentation and for our reference, caught or not for our
  controls.

What was observed outside a library's documentation is shown for both, not compared: the library promises nothing there,
and an alarm lost in one run may not be lost in another. Trial counts and the longest wait of an interrupt depend on the
board and the run, and are not compared either.

</details>

<details markdown="1">
<summary><h2 id="the-protocol-buffers-records">The Protocol Buffers records</h2></summary>

`records/protobuf/<board>/<adapter>.json`, one per board and configuration, eight images each
([`records/`](../../records/README.md)). Beside `libs.lock` the script fetches the generators' Python packages of
`kinds/protobuf/pywheels.lock` (each checked by its sha256) and the Rust crates of `kinds/protobuf/rust/Cargo.lock`.
Rebuild them, without a board:

```sh
bash kinds/protobuf/bench/protoverify.sh records/protobuf/stm32g474/pb_{micropb_cpp,nanopb,pbview,roo_pb}.json
```

There is no script for this kind that writes and runs the images on a board of yours. The images are those of
`kinds/protobuf/bench/pbbuild.sh`, and `kinds/protobuf/bench/run-pb.py` runs them as in our series
([the bench's README](../../kinds/protobuf/bench/README.md)).

</details>

<details markdown="1">
<summary><h2 id="the-cryptographic-primitives-records">The cryptographic primitives' records</h2></summary>

They lie under their library, a directory per configuration (`libs/<library>/crypto/<unit>/configs/<id>/records/`):
`crypto-<date>/<board>.json`, one per board with its eight images, and `crypto-host-<date>/host.json`, the known answers
on the host. Rebuild them, without a board:

```sh
bash kinds/crypto/bench/cryptoverify.sh libs/bearssl/crypto/*/configs/*/records/crypto-2*/*.json
bash kinds/crypto/bench/cryptohostverify.sh libs/bearssl/crypto/*/configs/*/records/crypto-host-*/host.json
```

The second runs the known answers on the host again and compares the sets, their counts and the verdict.

The published test vectors are in `kinds/crypto/vectors/`, except NIST's file for AES-GCM (9.2 MB): the second command
fetches it from NIST and checks its SHA-256 against `vectors.lock` there.

There is no script for this kind that writes and runs the images on a board of yours.

</details>

## <span id="2-run-it-on-your-own-board"></span>Run it on your own board

Only the six board models of the [method page](../../site/content/method.md#hardware) give numbers that can be compared
with ours: the counts are cycles of a particular core, flash and bus. Results from other boards are
[welcome too](#send-us-your-result), but as a board of their own.

<details markdown="1">
<summary><h3 id="with-one-command">With one command</h3></summary>

Connect the board by its debug USB port, the Pico 2 through the Raspberry Pi Debug Probe. No extra probe is needed. Then,
in a clone of the repository:

```sh
./repeat.sh --check            # the tools, the image and the board
./repeat.sh                    # quick: a few benchmark configurations and two stress modes, 15-25 minutes
./repeat.sh --level full       # every benchmark configuration, twice, and every stress mode, 2-4 hours
```

It builds the firmware, runs it, compares your record with ours and packs everything, with the probe's firmware version,
into one archive to [send us](#send-us-your-result). The benchmark is compared image by image and mean by mean, the stress
test library by library against our night campaign.

It needs Linux, git, Podman, `jq`, Python 3, `probe-rs` 0.32 with its udev rules (OpenOCD 0.12 for the SAM D20 Xplained
Pro) and the toolchain image (`./repeat.sh --build-image` builds it).

| Option | What it does |
|---|---|
| `--board` | chooses the board when several are connected |
| `--only bench`, `--only stress` | runs one of the two |
| `--nrf5-sdk PATH` | Nordic's nRF5 SDK zip, which the nRF5340 DK's benchmark needs and we may not redistribute (`firmware/nrf5340-rb-bench/nrf5-sdk.lock` names the file and its checksum) |

Each stress test is built from the source at the commit of our record, the benchmark from the tree as it is. For most of
our records that gives the same images byte for byte, and your board then runs the firmware we ran. [Which records are the
exception](#records-that-do-not-rebuild-from-a-release-tree).

The nRF5340 DK's debug port can be locked after a power-on: [how to recover the
board](#the-nrf5340-dk-after-a-power-on).

</details>

<details markdown="1">
<summary><h3 id="what-the-full-level-takes">What the full level takes</h3></summary>

Each stress test writes the board's flash once, and so does each benchmark bundle. The quick level runs up to six
configurations of one bundle (one write), the full level every bundle of the board:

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
already on the board.

</details>

<details markdown="1">
<summary><h3 id="step-by-step">Step by step</h3></summary>

You need the board, `probe-rs` 0.32 (OpenOCD 0.12 for the SAM D20 Xplained Pro), `jq` and the toolchain image.

```sh
cd firmware/nrf5340-rb-bench
BUNDLE=0 bash onebuild.sh table stm32g474            # the images of bundle 0 (fetches the pinned libraries, once)
python3 run-one.py stm32g474 $HOME/my-runs/g474 --bundle 0 --flash --passes 1 \
    --adapter adapter_lwrb,adapter_etl_isr           # one flash write, 16 runs, about 2 minutes
python3 onerecords.py --out $HOME/my-records $HOME/my-runs/g474
cd ../..
lab/tools/compare-records.py records/bench-v2/stm32g474 $HOME/my-records/stm32g474
```

With more than one probe connected, set `PROBE=VID:PID:SERIAL`. The board is one of `nrf5340`, `stm32g0b1`, `stm32g474`,
`stm32h723`, `samd20`, `rp2350`.

Without `BUNDLE` and `--bundle` every bundle of the board is built and run, without `--adapter` every configuration in
them. A configuration's eight placements can lie in two bundles: `onerecords.py` makes a record only of a whole
configuration and names those it leaves out. Our records hold two passes (`--passes 2`).

`compare-records.py` first says, image by image, whether your firmware is the same as ours (the bytes in flash and the
address), then compares every mean of every placement. The counts are cycles of the core, so your board's clock does not
enter. The tolerance is 1 % (`--tol` changes it), since in our lab the same firmware on the same board gives the same
means run after run. We have one specimen of each board; whether a second one agrees to 1 % is what we would like to learn
from you.

If your firmware differs (another commit, compiler or flag), a difference in speed says nothing about the lab: moving code
by a few bytes can change a mean by several percent ([placement](../../site/content/compare.html)).

The stress tests:

```sh
cd firmware/nrf5340-rb-stress
BOARD=stm32g474 OUTDIR=$HOME/my-runs bash run.sh single     # also: block, dma, sweep, sweep-block, sweep-dma
cd ../rb-mp-stress                                         # two interrupts: several producers or consumers
BOARD=stm32g474 OUTDIR=$HOME/my-runs bash run.sh mpsc       # also: spmc; smp-mpsc, smp-spmc on the Pico 2
```

A stress run is random in its timing, so counts are not compared. What must agree is the verdict per configuration: the
negative control and the mutants must show errors, and a library that showed none in our record should show none in yours.
`run.sh` exits 0 only if that holds, and `compare-records.py` lists every configuration where the two records disagree.

A short run can miss a rare defect, so compare runs of similar length. Short reference runs, one per board and mode, are in
[`records/stress/`](../../records/README.md).

The comparison page's stress counts come from night campaigns of many runs. Each configuration has a summary per board and
mode under its own records (`campaign-<date>/<board>.json`: valid runs, runs with errors). Join a board's summaries and
compare a run of yours with them:

```sh
python3 firmware/nrf5340-rb-stress/reference.py merge $HOME/my-runs/reference-nucleo-g474re.json \
    libs/*/rb/*/configs/*/records/campaign-20261122/nucleo-g474re.json
python3 firmware/nrf5340-rb-stress/reference.py compare \
    $HOME/my-runs/reference-nucleo-g474re.json $HOME/my-runs/stm32g474-rb-stress-single-<time>.json
```

It marks a library NEW if it showed errors, or did not finish, where none of our runs of that mode did. Errors that our
runs showed too are only listed.

</details>

## Send us your result

We would like the record of any run on your own board, whether it agrees with ours or not. `repeat.sh` packs all of this
except what only you know, which it asks for in `info.txt`. Mail it to contact@verified-libs.org with:

- the JSON record, unchanged (it carries the commit, flags and firmware hash);
- the output of `compare-records.py` (and, for a stress run, of `reference.py compare`) against our record;
- the board's name and the revision printed on it, and the debug probe and its firmware version;
- how the board was powered, and anything you changed (solder bridges, external clock, another probe).

A record from a board model we do not have is welcome too, if you add the board layer (`firmware/common/<board>`) it was
built with. We publish what we receive only with your consent, and look into a result that disagrees with ours before
anything else. Results received are listed on [Repeated by others](../../site/content/repeats.md).

## When something does not match

### The notes under a record

A note never decides. It says which sources the script took (the "ground"), that the ELF file around the image differs
though the bytes in flash are the same, or that the bundle or the pins of other libraries in this tree are not the
record's.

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

In all four cases the script builds from the tree you have and compares. The bytes in flash, the address and the record's
own pins decide.

Run the scripts from the top of a release tree, or of a library's branch with the record at its path under `libs/` (the
script first joins the branch with its tools into a temporary tree).

### Records that cannot be checked

The exit code is 2 for each of these:

- `this tree is not known to rebuild it`: no ledger line says `MATCH`. The script stops for that record and names the
  library's commit to check it at. Our own reference and test configurations (the reference pools and timers, the boards'
  CRC units, and the deliberately wrong ones that show that a test can fail) belong to no library and have no ledger line.
- `nothing to compare`: the record holds no result for its board, of a configuration that this tree leaves out there.
- A record whose commit is `unknown` or ends in `+dirty` was made from uncommitted changes. The comparison page uses none.

Records made with ST's compilers (`COMPILER=st-gcc`, `st-clang`) need ST's own installer, which we may not redistribute.
They are not on the comparison page.

### Records that do not rebuild from a release tree

For some records the script says `DIFFERS` in a release tree. The measurements stand: each of these records rebuilds byte
for byte with the version of our tools and the commit of the library's branch that its ledger line names. There are three
reasons:

- The compiler flag `-ffreestanding`. Our tools now build the C libraries without it ([toolchain](method.md#toolchain)):
  the cryptographic ones from v1.21.41 on, the ring buffers and the pools from v1.21.42 on. Some images changed a little,
  and these records are from before: lwrb, FreeRTOS' stream buffer, ThreadX's block pool and pool-allocator on all six
  boards; pxq on the four boards that are not a Cortex-M0+; and on the two that are, diffstorm's circular buffer,
  RT-Thread's ring buffer and the cryptographic C libraries except tiny-crypto-c.
- Some Rust configurations: bbqueue, embassy-sync's Pipe, heapless and atomic-pool among the pools, rtic-time, and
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
| tools-v1.19.0 | `c0ab5766c421` | diffstorm's circular buffer, NuttX, ThreadX |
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

For the other kinds the script is the one its section names. A record whose ledger path begins with `records/` lies in the
library's branch under `libs/<library>/<kind>/<unit>/files/`.

### An older record of a stress test

Where the last `MATCH` line of a stress test's record names an older version of the tools than its library's line in
`RELEASE`, take the row of its library and version:

| Library | Version of the tools | Commit of the tools | Commit of the library |
|---|---|---|---|
| embassy | tools-v1.10.7 | `e7567287c577` | `3eb3ca9614c2` |
| embassy | tools-v1.18.1 | `7ae97bab1d30` | `5c302d0c7477` |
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
record names. What the rebuilt image puts in flash must still be the record's, byte for byte and at the same address.
`VL_REPO` is the tree to build from; without it, the script takes the one it lies in.

### An archived series

A series in [`records/archived.json`](../../records/README.md) is checked at its own public commit, not against the tree at
hand: clone the public repository with its history, check out the entry's `public_commit` and run the same command there on
the series' records. The nRF5340 DK's and the NUCLEO-H723ZG's records from before method version 3 are such series; the
results pages link them under each board.

### The nRF5340 DK after a power-on

The application core's debug port opens only when UICR.APPROTECT is Unprotected and firmware writes
CTRL-AP.APPROTECT.DISABLE after each reset (nRF5340 Product Specification v1.6, §8.2 "Access port protection").

| Bundle on the board | After a power-on |
|---|---|
| of method version 3, such as this tree's | Our boot stub (`firmware/common/benchboot.c`) copies UICR.APPROTECT and UICR.SECUREAPPROTECT into CTRL-AP at every boot, so the board stays reachable |
| from before it (the archived series) | The stub does not write CTRL-AP and starts no image: the debug port is locked, and a write or a run fails |

The first was shown on our board on 2026-11-26: after a power cycle with only our boot stub run, the debug port was open
and a run without a flash write measured as before
([report](../../reports/2026-11-26-method-version-3-reruns.md#the-watched-power-on-of-the-nrf5340-dk-passed)).

We recovered a locked board on 2026-11-25 with one command of probe-rs 0.32.0. It erases the application core's flash and
UICR (CTRL-AP ERASEALL), our bundles included; the network core is not touched:

```sh
probe-rs read --chip nRF5340_xxAA_APPONLY --allow-erase-all b32 0x00FF8000 1
```

probe-rs then writes UICR.APPROTECT and UICR.SECUREAPPROTECT to 0x50FA50FA (Unprotected) itself, and the command reads back
0x50FA50FA. With no reset and no power-on in between, write the bundle and run as usual: each image opens the port when it
starts, and it stays open until the next power-on.
