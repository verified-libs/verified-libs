#!/usr/bin/env python3
"""Build the public tree from the private repository.

Usage: public-export.py OUT_DIR          (OUT_DIR must not exist)
       public-export.py --check          (only report what blocks an export)

Takes the files committed at HEAD (no history, nothing uncommitted),
leaves out the paths in site/embargo-paths.txt, applies the embargo markup
in markdown files (site/embargo_strip.py), and then
refuses if any word from site/embargo.txt (case-insensitive) is still in a
file or a file name. It also refuses if a name from site/session-names.txt
(the names of the AI sessions that work on the project; a whole word,
case-insensitive) is in a file or a file name that would be exported: public
texts name no session (owner, 2026-11-26). Both lists are left out by path.
Nothing is pushed or published: the owner does that.

What is kept in the working repository (site/internal-paths.txt: the decision
log, plans, surveys, pilots, the host's setup and the tools that only run the
lab; the owner, 2026-11-27) is left out by path too. Where a published file
names such a path, its stub lab/public-stubs/PATH is exported at PATH in its
place; the folder lab/public-stubs is never exported, and a stub for a path
that is not internal is refused. Then every relative link of an exported
markdown file must name a path of the export: a link to an internal path
without a stub, or to any other path the export lacks, is refused (a site
page's link to another page by its name, as results-crc.md, is the site
build's to check: site/check_links.py).

The records under records/ name the commit they were made at. They are
committed after that commit, so it is never the exported one. The export
therefore writes two files: EXPORTED_FROM (the exported commit) and
SAME_SOURCES (the records' commits whose test sources, TEST_SOURCES below,
are those of the exported commit; documentation aside; or those but for
safe additions: carry_ok(), lab/tools/append-safe.txt). verify-build.sh
and repeat.sh rebuild a record from the exported tree if its commit is in
one of the two.

A record of a commit with other test sources may be shown if the tree
still builds, byte for byte, the image it was measured from, and runs and
judges it the same way (method.html#log-2026-11-22-same-image). The export takes that from
two things: the host side of the test sources (side() below) is the same at
the record's commit and at HEAD, and the ledger (records/ledger)
(lab/tools/image-ledger.py: a rebuild of the record from this tree's
sources) says the image matches. Any other record cannot be checked
against the tree, and the export is refused; but for a campaign summary
(records/campaign: the runs of a campaign counted, no image of its own),
which stands when its commit has records that hold an image and every one
of them stands so (is_summary(); the reviewer's ruling (A), 2026-12-06). A stress record of which only
some libraries' images match is refused too, until the page data says per
library which record it rests on.

The records of benchmark version 2 (records/bench-v2, one per board and
configuration, eight images each) are held the same way, per record: the
ledger entry must be of the record as it is (one checksum over its eight
images, their addresses, the fixed part and the boot stub) and say that
the tree builds all of it. So a change of one library stops the export
for that library's records only, until they are measured again. On the
host side the files the images are built by (V2_BUILT_BY: the build
scripts, the list of configurations, the slot table) may differ, as the
rebuild shows what they build; any other host-side file (the decoder of
the result words, the runner, the board table) must be the record's, but
for recorded host fixes.

A host fix (records/host-fixes.json, method.html#log-2026-11-23-host-fixes) is a recorded
change of one of the files in HOST_FIXABLE: the runner of benchmark version
2 and the two tools that make and check its records, and the ISR stress
campaign script overnight.sh (its library filter, DECISIONS 2026-11-29: it
picks the runs and passes them to run.sh, which builds and judges). They
build no image.
Records of a commit whose image side is that of HEAD, and whose host side
differs from HEAD's only by recorded fixes of those files, pass as records
of the same sources. A fix that touches how the numbers are read from the
board or worked out is not a host fix: the series is measured again.

An archived series (records/archived.json, method.html#log-2026-11-23-v2) is a
published set of records that is no longer held against the tree at hand:
it is checked against its own commit, which stays in the public
repository's history. The export takes such records if they are byte for
byte the ones that were archived and the test sources of their commit are
those of the commit the series was published from.
`public-export.py --archive-digest COMMIT [PREFIX...]` prints the count and
checksum for a new entry of that file. An entry may have "paths", prefixes of
record paths under records/ (e.g. "bench-v2/nrf5340/"): it then archives only
those records of its commit, and the commit's other records are held as if
it had no entry (method version 3, method.html#log-2026-11-26-v3: the boards measured
again are archived, the others stay current). An entry none of whose
records is in the tree any more is a series kept only in the public history
it names (its public commit): nothing to check in the tree. Its records were
replaced at their paths by those measured again. A set that is only partly
gone, or changed, still stops the export.

The records of the CRC kind (records/crc, one per board and configuration,
kinds/crc/bench/crcrecords.py) have test sources of their own,
CRC_TEST_SOURCES: the kind's directory but for its host tests and proofs
(CRC_NOT_SOURCES), the board support under firmware/common, the programs of
benchmark version 2 the kind uses by import, and the three lab files. A
change elsewhere under firmware/ does not touch them, and a change in
kinds/crc does not touch the ring-buffer records; a change under
firmware/common counts for both. The export writes the CRC records'
commits whose test sources are those of HEAD (or those but for recorded
host fixes, or those but for safe additions: carry_ok(),
lab/tools/append-safe.txt) to SAME_SOURCES_CRC, as SAME_SOURCES for the ring buffers
(kinds/crc/bench/crcverify.sh reads it).

A CRC record of a commit with other CRC test sources is held as a record
of benchmark version 2 is (method.html#log-2026-11-22-same-image, the same-image rule for
the CRC kind): the ledger (records/ledger, entry crc/<board>/<file>)
must be of the record as it is (one checksum over its eight images, their
addresses, the fixed part, the boot stub, the toolchain image and the
layout) and say that kinds/crc/bench/crcverify.sh with VL_TREE=1 builds all
of it from the tree; and the host side must stand (crc_host_stands). The
CRC test sources are on three sides (crc_side()):
  image     compiled or linked into an image: the adapters, the reference,
            the bench program, the shims, the Rust crate, the pins of the
            libraries (libs.lock, generated.lock), the kind's Makefile,
            firmware/common's sources and linker scripts. A change is held
            by the rebuild.
  built by  host files that only build images (CRC_BUILT_BY): build.sh,
            onebuild.sh, onecrc.py, crcslots.py, configs.txt, slots.txt,
            boards.txt and ramtables.txt (which boards a configuration is
            built for, and which tables onecrc.py moves to RAM),
            crcany.models, fetch.sh, .gitignore of the kind;
            firmware/common's bundle.py and libc-objs.sh; version 2's
            onebundle.py and oneslots.py; lab/tools/source-commit.sh. A
            change is held by the rebuild, as an image file.
  host      what runs the images, reads the result words and writes and
            checks the records: run-crc.py, crcrecords.py, version 2's
            run-one.py and decode.py, firmware/common's uart_host.py and
            samd20/bin/probe-rs, lab/boards.conf, lab/tools/boardpower.sh,
            and crcverify.sh, the check of a record. Every file of the
            kind not named here is host side too. A change must lead to
            HEAD's file by recorded host fixes, which are allowed only for
            CRC_HOST_FIXABLE (the runner, the record writer and the check
            of a record) and run-one.py, already in HOST_FIXABLE; any
            other change stops every CRC record of that commit until the
            series is measured again. A recorded fix of run-one.py counts
            for the records of both kinds, so its entry (what it changes
            in the numbers, and its control) must cover both.
repeat.sh and crccompare.py measure nothing and check no record; they are
in CRC_NOT_SOURCES with the host tests and proofs.

The pools kind (records/pools, kinds/pools/bench/poolrecords.py) is held
by the same rule with lists of its own (KINDS): POOLS_TEST_SOURCES (its
directory, the board support, version 2's programs it imports, the three
lab files), POOLS_NOT_SOURCES (host tests, the proof, the check of
MemoryPool v0.1.0, the cross-size builds, and the host-only files they use:
ports/host, shims/host, extract.py and the kind's Makefile, which builds
host tests only; and claims.tsv, what the libraries document about
interrupts, which the pages show and no image or run uses; repeat.sh and
poolscompare.py, which measure nothing and check no record),
POOLS_BUILT_BY (onebuild.sh, onepool.py, poolslots.py,
configs.txt, slots.txt, boards.txt, fetch.sh, .gitignore, and the shared
files the CRC kind's list names) and POOLS_HOST_FIXABLE (run-pools.py,
poolrecords.py, poolverify.sh). Its records' commits go to
SAME_SOURCES_POOLS. A change in kinds/pools touches neither the ring
buffers' nor the CRC kind's records, and the reverse. Its ledger entries
(pools/<board>/<file>, held by "sources_pools") are not made yet by
image-ledger.py: until they are, a pools record of a commit with other
test sources than HEAD's (but for recorded host fixes) stops the export.

The pools concurrency series (records/pools-isr, kinds/pools-isr,
method-pools.html#log-2026-11-27-isr) is held by the same rule with
lists of its own: POOLS_ISR_TEST_SOURCES (its directory and every test
source of the pools kind, whose adapters, libraries and build its images
are made of), POOLS_ISR_NOT_SOURCES (its host check and the files only that
uses, its no-board tests, its job and smoke scripts, and the pools kind's
own POOLS_NOT_SOURCES),
POOLS_ISR_BUILT_BY (build.py, onebuild.sh, .gitignore, and the pools kind's
POOLS_BUILT_BY) and POOLS_ISR_HOST_FIXABLE (run-isr.py, isrrecords.py,
decode.py, covmap.py, bench/isrverify.sh). Its records' commits go to
SAME_SOURCES_POOLS_ISR. Its check of a record (bench/isrverify.sh) came
after the series: a recorded host fix from "none" (ABSENT) adds a host file
the record's commit did not have.
Its records carry one image each, not an image list: they are held by
isr_images_digest (the image's address and bytes, the boot stub, the bundle
and the toolchain image), not by crc_images_digest. A kind is held by the
ledger only if it has a check of a record (its "verify" in KINDS, the script
image-ledger.py rebuilds its records with); a kind without one fails
closed: a record of a commit whose sources differ from HEAD's stops the
export ("no check of a record ..."), whatever the ledger holds for it.
Nothing of the other kinds changes.

The timers concurrency series (records/timers-isr/<bundle>/<board>/,
kinds/timers/bench) is held the same way: TIMERS_ISR_TEST_SOURCES (the
kind's directory, whose adapters, shims, ports, Rust library, harness and
the classes in contract.c are built into its images; the pools kind's
board class and runner and the pools concurrency series' runner, decoder
and coverage map it imports; the board support and version 2's programs
they import; the three lab files), TIMERS_ISR_NOT_SOURCES (its host test
and checks, its no-board test and probe, its job and smoke scripts, and
claims.tsv, which no image or run uses), TIMERS_ISR_BUILT_BY (build.py,
onebuild.sh, fetch.sh, zgen.sh and the stand-in Python modules zgen.sh runs
Zephyr's scripts with, .gitignore, and the pools kind's POOLS_BUILT_BY) and
TIMERS_ISR_HOST_FIXABLE (run-timers.py, records.py, decode.py,
bench/timersverify.sh). Its records' commits go to SAME_SOURCES_TIMERS_ISR.
Its records carry one image each, held by isr_images_digest as the pools
concurrency series'. Its check of a record is bench/timersverify.sh.

The timers kind's one-context series (records/timers/<board>/<adapter>.json,
cycles, and records/timers/sizes/<board>.json, bytes;
lab/plans/2026-11-28-timers-cost.md) is held the same way: TIMERS_TEST_SOURCES
(the kind's directory, the pools kind's image builder and runner it
imports, the board support and version 2's programs, the three lab files),
TIMERS_NOT_SOURCES (the concurrency series' list, and this series' no-board
tests, job and smoke scripts), TIMERS_BUILT_BY (onetimer.py, timerslots.py,
costbuild.sh, build.py whose configurations it builds, the configuration,
slot, sizes-only and counted-apart tables, and the concurrency series'
TIMERS_ISR_BUILT_BY) and TIMERS_HOST_FIXABLE (run-cost.py, costrecords.py,
costdecode.py, bench/costverify.sh). Its records' commits go to
SAME_SOURCES_TIMERS. Its records are held by timers_images_digest: a cycle
record by crc_images_digest (its eight images), a sizes record by every
configuration's images, the null image, the fixed part and the toolchain
image. Its check of a record is bench/costverify.sh.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "site"))
from embargo_strip import strip_embargo   # noqa: E402


# What a record's firmware is built from and run with: firmware/ and the
# lab files its scripts use.
TEST_SOURCES = ["firmware", "lab/boards.conf", "lab/tools/source-commit.sh", "lab/tools/boardpower.sh"]
# The CRC kind (records/crc): what its images are built from and run with.
CRC_RECORDS = "records/crc/"
CRC_TEST_SOURCES = ["kinds/crc", "firmware/common"] + ["firmware/nrf5340-rb-bench/" + n for n in (
    "onebundle.py", "oneslots.py", "run-one.py", "decode.py")] + TEST_SOURCES[1:]
# In kinds/crc but neither built into an image nor used to build, run or record one: host tests, proofs,
# the comparisons of step 4, and the tools that repeat or compare runs without making or checking a record
# (repeat.sh, crccompare.py). Every other file of the directory counts, a new one too.
CRC_NOT_SOURCES = tuple("kinds/crc/" + n for n in (
    "proof/", "test_crc.c", "adapters_broken.c", "ref_check.c", "ref_check.py", "cross_main.c", "cross.sh",
    "loops.py", "sizes.py", "run.sh", "bench/test_crcrecords.py", "repeat.sh", "bench/crccompare.py"))
# Host files of the CRC kind that only build images: a change is held by the rebuild (image-ledger.py).
CRC_BUILT_BY = tuple("kinds/crc/" + n for n in (
    ".gitignore", "bench/build.sh", "bench/onebuild.sh", "bench/onecrc.py", "bench/crcslots.py", "configs.txt",
    "slots.txt", "crcany.models", "fetch.sh", "boards.txt", "ramtables.txt")) + ("firmware/common/bundle.py", "firmware/common/libc-objs.sh") + tuple(
    "firmware/nrf5340-rb-bench/" + n for n in ("onebundle.py", "oneslots.py")) + ("lab/tools/source-commit.sh",)
# Host files of the CRC kind a recorded fix may change without a new series: the runner, the record writer
# and the check of a record.
CRC_HOST_FIXABLE = ("kinds/crc/bench/run-crc.py", "kinds/crc/bench/crcrecords.py", "kinds/crc/bench/crcverify.sh")
# The pools kind (records/pools), held as the CRC kind: its own directory, the board support, the programs of
# version 2 it uses by import, and the three lab files.
POOLS_RECORDS = "records/pools/"
POOLS_TEST_SOURCES = ["kinds/pools", "firmware/common"] + ["firmware/nrf5340-rb-bench/" + n for n in (
    "onebundle.py", "oneslots.py", "run-one.py", "decode.py")] + TEST_SOURCES[1:]
# In kinds/pools but neither built into an image nor used to build, run or record one: the host tests and
# their files (the host ports and shims, CMSIS-RTX's extract, the kind's Makefile, which builds host tests
# only), the proof, the check of MemoryPool v0.1.0, the cross-size builds.
POOLS_NOT_SOURCES = tuple("kinds/pools/" + n for n in (
    "proof/", "checks/", "test_pool.c", "ports/host/", "shims/host/", "extract.py", "Makefile", "run.sh",
    "cross_main.c", "cross.sh", "sizes.py", "bench/test_poolrecords.py",
    "claims.tsv",    # what the libraries document about interrupts: shown on the pages, not used by an image or a run
    "repeat.sh", "bench/poolscompare.py"))   # repeat and compare runs without making or checking a record
POOLS_BUILT_BY = tuple("kinds/pools/" + n for n in (
    ".gitignore", "bench/onebuild.sh", "bench/onepool.py", "bench/poolslots.py", "configs.txt", "slots.txt",
    "boards.txt", "fetch.sh")) + ("firmware/common/bundle.py", "firmware/common/libc-objs.sh") + tuple(
    "firmware/nrf5340-rb-bench/" + n for n in ("onebundle.py", "oneslots.py")) + ("lab/tools/source-commit.sh",)
POOLS_HOST_FIXABLE = ("kinds/pools/bench/run-pools.py", "kinds/pools/bench/poolrecords.py", "kinds/pools/bench/poolverify.sh")
# The pools concurrency series (records/pools-isr): its images are built from the pools kind's sources and its
# own directory, so both count; its host check and tests do not.
POOLS_ISR_RECORDS = "records/pools-isr/"
POOLS_ISR_TEST_SOURCES = ["kinds/pools-isr"] + POOLS_TEST_SOURCES
POOLS_ISR_NOT_SOURCES = tuple("kinds/pools-isr/" + n for n in (
    "contract.c", "excl_host.h", "rtx_excl_prelude.h", "ARMCM_isr.h", "no_gthreads.h", "Makefile", "run.sh",
    "test_decode.py", "test_runner.py", "enqueue.sh", "smoke-check.sh")) + POOLS_NOT_SOURCES
POOLS_ISR_BUILT_BY = tuple("kinds/pools-isr/" + n for n in ("build.py", "onebuild.sh", ".gitignore")) + POOLS_BUILT_BY
POOLS_ISR_HOST_FIXABLE = tuple("kinds/pools-isr/" + n for n in (
    "run-isr.py", "isrrecords.py", "decode.py", "covmap.py", "bench/isrverify.sh"))
# The timers concurrency series (records/timers-isr/<bundle>/<board>/): its images are built from the kind's own
# directory (adapters, shims, ports, the Rust library, the harness bench/main.c, trial.h, timer.h, and contract.c,
# whose classes build.py builds into each image) by bench/build.py, which takes the board class from the pools
# kind's onepool.py; its runner imports the pools concurrency series' run-isr.py (and through it decode.py and the
# pools kind's run-pools.py), its record writer that series' covmap.py and the pools kind's poolrecords.py.
TIMERS_ISR_RECORDS = "records/timers-isr/"
TIMERS_ISR_TEST_SOURCES = ["kinds/timers"] + ["kinds/pools/bench/" + n for n in (
    "onepool.py", "run-pools.py", "poolrecords.py")] + ["kinds/pools-isr/" + n for n in (
    "run-isr.py", "decode.py", "covmap.py")] + ["firmware/common"] + ["firmware/nrf5340-rb-bench/" + n for n in (
    "onebundle.py", "oneslots.py", "run-one.py", "decode.py")] + TEST_SOURCES[1:]
# In kinds/timers but neither built into an image nor used to build, run or record one: the host test and its
# checks, the no-board runner test, the compile probe of step 2a, the job and smoke scripts, and claims.tsv (what
# the libraries document, which the pages show and no image or run uses); and, as for the CRC and pools kinds, the
# repeat from outside and its compare step, which measure nothing and check no record (repeat.sh,
# bench/timerscompare.py), and their no-board test (bench/test_repeat.py).
TIMERS_ISR_NOT_BASE = tuple("kinds/timers/" + n for n in (
    "test_timers.c", "run.sh", "check_claims.py", "claims.tsv", "bench/test_runner.py", "bench/xprobe.sh",
    "bench/enqueue.sh", "bench/smoke-check.sh", "repeat.sh", "bench/timerscompare.py", "bench/test_repeat.py",
    # a held configuration's rows of claims.tsv (2026-12-04, Zephyr k_timer), as claims.tsv itself
    "held/claims.tsv"))
# the one-context series' own files (records/timers, below): none is built into a concurrency image or used to
# build, run or record one, so they are not that series' sources
TIMERS_COST_FILES = tuple("kinds/timers/" + n for n in (
    "bench/onemain.c", "bench/null_timer.c", "bench/onetimer.py", "bench/timerslots.py", "bench/costbuild.sh",
    "bench/apart.txt", "configs.txt", "slots.txt", "sizes-only.txt", "bench/run-cost.py", "bench/costrecords.py",
    "bench/costdecode.py", "bench/costverify.sh", "bench/test_costrunner.py", "bench/test_costrecords.py",
    "bench/enqueue-cost.sh", "bench/smoke-cost.sh"))
TIMERS_ISR_NOT_SOURCES = TIMERS_ISR_NOT_BASE + TIMERS_COST_FILES
TIMERS_ISR_BUILT_BY = tuple("kinds/timers/" + n for n in (
    "bench/build.py", "bench/onebuild.sh", "fetch.sh", "zgen.sh", ".gitignore",
    "shims/zephyr/py/README", "shims/zephyr/py/elftools/__init__.py", "shims/zephyr/py/elftools/elf/__init__.py",
    "shims/zephyr/py/elftools/elf/elffile.py", "shims/zephyr/py/elftools/elf/sections.py",
    "shims/zephyr/py/packaging/__init__.py", "shims/zephyr/py/packaging/version.py")) + POOLS_BUILT_BY
TIMERS_ISR_HOST_FIXABLE = tuple("kinds/timers/bench/" + n for n in (
    "run-timers.py", "records.py", "decode.py", "timersverify.sh"))
# The timers kind's one-context series (records/timers/: cycles per board and configuration, and sizes/ per board):
# its images are built from the kind's own directory (the adapters, shims, ports and Rust library of the concurrency
# series, bench/onemain.c, trial.h, timer.h, bench/null_timer.c) by bench/onetimer.py, which takes each
# configuration's objects from bench/build.py and the board class, link map reader and image helpers from the pools
# kind's onepool.py; its runner imports the pools kind's run-pools.py (and through it version 2's run-one.py).
TIMERS_RECORDS = "records/timers/"
TIMERS_TEST_SOURCES = ["kinds/timers"] + ["kinds/pools/bench/" + n for n in ("onepool.py", "run-pools.py")] + [
    "firmware/common"] + ["firmware/nrf5340-rb-bench/" + n for n in (
    "onebundle.py", "oneslots.py", "run-one.py", "decode.py")] + TEST_SOURCES[1:]
# In kinds/timers but neither built into an image nor used to build, run or record one: what the concurrency series
# leaves out (its host test and checks, claims.tsv, the repeat), and this series' no-board tests, job and smoke
# scripts.
TIMERS_COST_ONLY_NOT = tuple("kinds/timers/bench/" + n for n in (
    "test_costrunner.py", "test_costrecords.py", "enqueue-cost.sh", "smoke-cost.sh"))
TIMERS_NOT_SOURCES = TIMERS_ISR_NOT_BASE + TIMERS_COST_ONLY_NOT
TIMERS_BUILT_BY = tuple("kinds/timers/" + n for n in (
    "bench/onetimer.py", "bench/timerslots.py", "bench/costbuild.sh", "configs.txt", "slots.txt", "sizes-only.txt",
    "bench/apart.txt")) + TIMERS_ISR_BUILT_BY
TIMERS_HOST_FIXABLE = tuple("kinds/timers/bench/" + n for n in (
    "run-cost.py", "costrecords.py", "costdecode.py", "costverify.sh"))
# The Protocol Buffers kind (records/protobuf/<board>/<adapter>.json; lab/plans/2026-11-29-protobuf-kind.md): its
# images are built from the kind's own directory (the adapters, our reference, the harness bench/pbmain.c, the Rust
# crates of rust/, the generators' scripts of gen/ and the board's inputs bench/vectors.py makes) by bench/onepb.py,
# which takes the board class, link map reader and image helpers from the pools kind's onepool.py; its runner imports
# the pools kind's run-pools.py (and through it version 2's run-one.py).
PROTOBUF_RECORDS = "records/protobuf/"
PROTOBUF_TEST_SOURCES = ["kinds/protobuf"] + ["kinds/pools/bench/" + n for n in ("onepool.py", "run-pools.py")] + [
    "firmware/common"] + ["firmware/nrf5340-rb-bench/" + n for n in (
    "onebundle.py", "oneslots.py", "run-one.py", "decode.py")] + TEST_SOURCES[1:]
# In kinds/protobuf but neither built into an image nor used to build, run or record one: step A's host tests
# (host/), the host run of the harness that checks step A's verdicts (bench/hostrun.py and the files only it
# builds), the check of the board's inputs, the no-board tests, the job and smoke scripts, claims.tsv (what the
# libraries document, which the pages show and no image or run uses).
PROTOBUF_NOT_SOURCES = tuple("kinds/protobuf/" + n for n in (
    "host/", "bench/hostrun.py", "bench/host_board.h", "bench/host_run_shim.c", "bench/vectors_check.c",
    "bench/test_pbrunner.py", "bench/test_vfpcheck.py", "bench/enqueue-pb.sh", "bench/smoke-pb.sh", "claims.tsv",
    # the held configurations' parts of the same: their fuzzing, claims, the host run's file names, and the export's
    # own lists (the names its test looks for, the GPL-3.0 headers)
    "held/fuzz.sh", "held/claims.tsv", "held/hostrun.json", "held/gpl-headers.txt",
    "held/differences.tsv", "held/licences.json",   # the host records' classes and licences (host/hostrecords.py)
    # the pins hostrun.py made the verdicts at (lab/tools/preflight.py check 4b; the reviewer, 2026-12-04)
    "bench/expected-sets.pins.json", "held/expected-sets.pins.json"))
# The held configurations (kinds/protobuf/held/, left out of the export by path; lab/plans/2026-11-29-protobuf-kind.md,
# section 12) count as the kind's sources here, so a change in them is held as any other; their tables, recipes and
# generators only build images ("built by": an entry ending in "/" is a directory).
PROTOBUF_BUILT_BY = tuple("kinds/protobuf/" + n for n in (
    ".gitignore", "bench/onepb.py", "bench/pbslots.py", "bench/pbbuild.sh", "bench/vectors.py", "configs.txt",
    "slots.txt", "fetch.sh", "fetch-py.sh", "libs.lock", "pywheels.lock", "schema/", "options/", "gen/",
    "held/configs.txt", "held/slots.txt", "held/libs.lock", "held/recipes.py", "held/gen.sh", "held/gen/",
    "held/options/")) + POOLS_BUILT_BY
PROTOBUF_HOST_FIXABLE = tuple("kinds/protobuf/" + n for n in (
    "bench/run-pb.py", "bench/pbrecords.py", "bench/pbdecode.py", "bench/protoverify.sh",
    # step A's verdicts the records are judged by: a fix may move them between files, never change one, but for a
    # configuration's own verdicts at its library's new pin, when no record of its earlier pin is left under records/
    # (the reviewer's ruling, 2026-12-03; test-public-export.sh checks each such fix with lab/tools/json-same-but.py)
    "bench/expected-sets.json", "held/expected-sets.json"))
# The kinds with test sources of their own: kind -> what holds its records (the ring buffers are the rest
# of records/). "name" is the kind as the output says it, "same" the file of the export that lists the
# records' commits with HEAD's test sources (the kind's verify script reads it).
# "digest" is the checksum over what a record was measured from (a function of the record, set below, after the
# functions), "verify" the kind's check of a record, which image-ledger.py rebuilds its records with (None: the
# kind has none, and the ledger holds none of its records: they fail closed).
KINDS = {
    "crc": {"records": CRC_RECORDS, "sources": CRC_TEST_SOURCES, "not": CRC_NOT_SOURCES, "built_by": CRC_BUILT_BY,
            "name": "CRC", "same": "SAME_SOURCES_CRC", "verify": "kinds/crc/bench/crcverify.sh"},
    "pools": {"records": POOLS_RECORDS, "sources": POOLS_TEST_SOURCES, "not": POOLS_NOT_SOURCES,
              "built_by": POOLS_BUILT_BY, "name": "pools", "same": "SAME_SOURCES_POOLS",
              "verify": "kinds/pools/bench/poolverify.sh"},
    "pools-isr": {"records": POOLS_ISR_RECORDS, "sources": POOLS_ISR_TEST_SOURCES, "not": POOLS_ISR_NOT_SOURCES,
                  "built_by": POOLS_ISR_BUILT_BY, "name": "pools concurrency", "same": "SAME_SOURCES_POOLS_ISR",
                  "verify": "kinds/pools-isr/bench/isrverify.sh"},
    "timers-isr": {"records": TIMERS_ISR_RECORDS, "sources": TIMERS_ISR_TEST_SOURCES, "not": TIMERS_ISR_NOT_SOURCES,
                   "built_by": TIMERS_ISR_BUILT_BY, "name": "timers concurrency", "same": "SAME_SOURCES_TIMERS_ISR",
                   "verify": "kinds/timers/bench/timersverify.sh"},
    "timers": {"records": TIMERS_RECORDS, "sources": TIMERS_TEST_SOURCES, "not": TIMERS_NOT_SOURCES,
               "built_by": TIMERS_BUILT_BY, "name": "timers", "same": "SAME_SOURCES_TIMERS",
               "verify": "kinds/timers/bench/costverify.sh"},
    "protobuf": {"records": PROTOBUF_RECORDS, "sources": PROTOBUF_TEST_SOURCES, "not": PROTOBUF_NOT_SOURCES,
                 "built_by": PROTOBUF_BUILT_BY, "name": "Protocol Buffers", "same": "SAME_SOURCES_PROTOBUF",
                 "verify": "kinds/protobuf/bench/protoverify.sh",
                 # the host records (step A's host tests, protobuf-host/1): no image, no board, nothing to rebuild
                 "not_records": ("records/protobuf/host/",)},
}
# The GPL-3.0-only files (lab/plans/2026-11-29-protobuf-kind.md, section 12): every exported file that includes one of
# the headers of GPL_HEADERS (read from git HEAD: a file of the held configurations, so the list itself is never
# exported) carries "SPDX-License-Identifier: GPL-3.0-only" in its first lines; every exported file that carries it is
# named in the GPL section of GPL_NOTES, and every file named there is exported with it. Anything else stops the export.
GPL_HEADERS = "kinds/protobuf/held/gpl-headers.txt"
HELD_NAMES = "site/held-names.txt"
GPL_NOTES = "kinds/protobuf/LICENSE-NOTES.md"
C_SUFFIXES = (".c", ".h", ".cpp", ".hpp", ".cc", ".hh", ".cxx", ".hxx")
GPL_LINE = re.compile(r"^\s*(?://|#|/\*|\*|--)?\s*SPDX-License-Identifier:\s*GPL-3\.0-only\b")


def gpl_headers():
    """[(path prefix or "*", header file name)] of GPL_HEADERS at HEAD; [] if there is none."""
    r = subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{GPL_HEADERS}"], capture_output=True, text=True)
    return [tuple(ln.split(None, 1)) for ln in r.stdout.splitlines() if ln.strip() and not ln.startswith("#")] \
        if r.returncode == 0 else []


def includes_gpl_header(path, text, headers):
    """True if a C or C++ file includes a header of GPL_HEADERS that applies under its path."""
    if not path.endswith(C_SUFFIXES):
        return False
    names = [h for p, h in headers if p == "*" or path.startswith(p)]
    if not names:
        return False
    inc = re.compile(r'^\s*#\s*include\s*[<"](?:[^">]*/)?(' + "|".join(re.escape(n) for n in names) + r')[">]', re.M)
    return bool(inc.search(text))


def gpl_marked(text):
    return any(GPL_LINE.match(line) for line in text.splitlines()[:5])


def gpl_named(notes):
    """The files the GPL section of LICENSE-NOTES.md names (backticked paths, relative to kinds/protobuf)."""
    m = re.search(r"\*\*Under GPL-3\.0-only\*\*(.*?)\*\*Under MIT", notes, re.S)
    return {"kinds/protobuf/" + n for n in re.findall(r"`([^`\s]+\.[A-Za-z0-9]+)`", m.group(1))} if m else set()


RECORD_COMMIT = re.compile(r'"(?:source_commit|bench_commit)":\s*"([0-9a-f]{12,40})"|"commits":\s*\[([^\]]*)\]')


def git_id(rev_path):
    r = subprocess.run(["git", "-C", ROOT, "rev-parse", "--verify", "-q", rev_path], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


# Compiled or linked into an image: a change shows in the image's checksum.
IMAGE_SUFFIXES = (".c", ".h", ".cpp", ".hpp", ".ld", ".mk", ".rs", ".toml", ".lock", ".S", ".s")
LEDGER = "records/ledger"   # the ledger: its files per unit (lab/tools/ledgerfiles.py; records/rebuilt.json until 2026-12-04)
ARCHIVED = "records/archived.json"
HOST_FIXES = "records/host-fixes.json"
# The host-side files a recorded fix may change without a new series: they
# run images and write, collect and check records, and build nothing.
# Host files of the ISR and two-interrupt stress tests whose recorded fixes count towards benchmark records only
# (DECISIONS 2026-12-01, superseding the exclusion of 2026-11-26): they build, run and judge no benchmark image or
# record. A stress or campaign record (records/stress, records/campaign) is never held through such a fix: it is of
# the tree it was made at, or of an archived series. The two tests of 2026-12-01 are added from "none" (ABSENT), which
# the version 2 rule (v2_host_stands) reads for these files.
BENCH_ONLY_FIXABLE = tuple("firmware/" + n for n in (
    "nrf5340-rb-stress/run.sh", "nrf5340-rb-stress/decode.py", "nrf5340-rb-stress/summarize.py",
    "nrf5340-rb-stress/reference.py", "rb-mp-stress/campaign.sh", "rb-mp-stress/run.sh",
    "nrf5340-rb-stress/test_group_order.sh", "nrf5340-rb-stress/test_parts.py"))
STRESS_RECORDS = ("stress/", "campaign/")   # under records/
HOST_FIXABLE = ("firmware/nrf5340-rb-bench/run-one.py", "firmware/nrf5340-rb-bench/onerecords.py",
                "firmware/nrf5340-rb-bench/oneverify.sh",
                "firmware/nrf5340-rb-stress/overnight.sh",
                # the DMA test's run script and decoder: no benchmark image or record is built, run or judged by them
                # (records/host-fixes.json, 2026-11-29: pxq's CacheAligned as the DMA test's library 7)
                "firmware/rb-dma-stress/run.sh", "firmware/rb-dma-stress/decode.py") + BENCH_ONLY_FIXABLE + CRC_HOST_FIXABLE + POOLS_HOST_FIXABLE + POOLS_ISR_HOST_FIXABLE + TIMERS_ISR_HOST_FIXABLE + TIMERS_HOST_FIXABLE + PROTOBUF_HOST_FIXABLE
# Benchmark version 2 (records/bench-v2): the host-side files its images are
# built by. A change in one of them is held like a change in a source file:
# the record stands if the tree still builds its images, byte for byte, at
# the same addresses (method.html#log-2026-11-23-far-call; the ledger, image-ledger.py).
V2_RECORDS = "records/bench-v2/"
V2_BUILT_BY = tuple("firmware/nrf5340-rb-bench/" + n for n in (
    "onebuild.sh", "onebundle.py", "oneslots.py", "configs.txt", "slots.txt", "fetch-libs.sh", "nrf5-sdk.sh"))


def v2_images_digest(rec):
    """One checksum for what a version 2 record was measured from: the
    fixed part, the boot stub, and each image's placement, address and
    bytes in flash."""
    lines = [rec["fixed_sha256"], rec["boot_image_sha256"]] + [
        f"{im['place']} {int(im['image_base'], 16):#x} {im['image_sha256']}" for im in sorted(rec["images"], key=lambda im: im["place"])]
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def crc_images_digest(rec):
    """One checksum for what a CRC record was measured from: as
    v2_images_digest, and the toolchain image and the layout, which
    crcverify.sh compares too."""
    extra = [f"toolchain_image {rec.get('toolchain_image')}", f"layout {rec.get('layout')}"]
    return hashlib.sha256("\n".join([v2_images_digest(rec)] + extra).encode()).hexdigest()


def isr_images_digest(rec):
    """One checksum for what a pools concurrency record (pools-isr/1) was
    measured from: one image per record, so its address and flash bytes,
    the boot stub, the whole bundle the image was in, and the toolchain
    image. KeyError if a field is missing."""
    lines = [f"image_base {int(rec['image_base'], 16):#x}", f"image_sha256 {rec['image_sha256']}",
             f"boot_image_sha256 {rec['boot_image_sha256']}", f"bundle {rec['bundle']} {rec['bundle_sha256']}",
             f"toolchain_image {rec['toolchain_image']}"]
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


# The two-core copies (the reviewer's rulings, 2026-12-03): the RP2350's library 41 (pxq's two-core form) is built
# and run with files of its own under firmware/, named *_xcore*: copies of the stress test's host scripts
# (run_xcore.sh, decode_xcore.py, merge_words_xcore.py, overnight_xcore.sh, uart_host_xcore.py), of its harness and
# Makefile (main_xcore.c, Makefile_xcore: library 41's image alone), its adapter (adapter_pxq_xcore.cpp), its test
# (test_xcore.sh) and the copies' differences from their originals (xcore-diffs/, which test_xcore.sh checks). They
# build, run, judge and record no other record, so side() does not count them (None, as documentation); a record of
# a two-core run (per_lib.xcore) is held to them apart: its commit's files must be HEAD's (xcore_ids()).
XCORE_HOST = re.compile(r"^firmware/(?:.*_xcore(?:\.[^/]+)?|.*/test_xcore\.sh|.*/xcore-diffs/[^/]+)$")


def side(path):
    """Which side of the test a file under TEST_SOURCES is on: "image"
    (compiled or linked into an image), None (documentation, and the
    two-core form's own files, XCORE_HOST), or "host" (what the images are built, run
    and judged with: scripts, judges, the board table, and every file of a
    kind not known here)."""
    if path.endswith(".md") or XCORE_HOST.match(path):
        return None
    if path.endswith(IMAGE_SUFFIXES) or os.path.basename(path) == "Makefile":
        return "image"
    return "host"


def xcore_ids(commit):
    """The two-core copies at commit (XCORE_HOST: path and blob, sorted); None if the commit is unknown."""
    r = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "-z", commit, "--", "firmware"], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout:
        return None
    return sorted(e for e in r.stdout.split("\0") if e and XCORE_HOST.match(e.split("\t", 1)[1]))


KINDS["crc"]["digest"] = KINDS["pools"]["digest"] = crc_images_digest
KINDS["pools-isr"]["digest"] = KINDS["timers-isr"]["digest"] = isr_images_digest


def timers_images_digest(rec):
    """One checksum for what a record of the timers kind's one-context series was measured from: a cycle record
    (timers-bench/1) as crc_images_digest (its eight images, the fixed part, the boot stub, the toolchain image and
    the layout); a sizes record (timers-sizes/1) over every configuration's images (placement, address, flash
    bytes), the null image, the fixed part and the toolchain image, which costverify.sh compares."""
    if rec.get("schema") != "timers-sizes/1":
        return crc_images_digest(rec)
    lines = [f"fixed {rec['fixed_sha256']}", f"null {rec['null']['sha256']}", f"toolchain_image {rec['toolchain_image']}"]
    for a in sorted(rec["rows"]):
        lines += [f"{a} {im['place']} {int(im['base'], 16):#x} {im['image_sha256']}"
                  for im in sorted(rec["rows"][a]["images"], key=lambda im: im["place"])]
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


KINDS["timers"]["digest"] = timers_images_digest
KINDS["protobuf"]["digest"] = crc_images_digest   # a cycle record's images, fixed part, boot stub, toolchain, layout


def kind_digest(rec, kind):
    """The kind's checksum of a record (KINDS "digest"), or None if the record lacks a field it needs."""
    try:
        return KINDS[kind]["digest"](rec)
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


_ids = {}


def source_ids(commit, kind=None):
    """(all, host): a checksum over the test sources at commit, and over
    their host side alone; of the ring buffers, or with a kind of KINDS
    of that kind. (None, None) if the commit is not in the repository."""
    paths, skip = (KINDS[kind]["sources"], KINDS[kind]["not"]) if kind else (TEST_SOURCES, ())
    if (commit, kind) not in _ids:
        r = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "-z", commit, "--", *paths],
                           capture_output=True, text=True)
        if r.returncode != 0 or not r.stdout:
            _ids[(commit, kind)] = (None, None)
        else:
            entries = sorted(e for e in r.stdout.split("\0") if e and side(e.split("\t", 1)[1])
                             and not e.split("\t", 1)[1].startswith(skip))
            host = [e for e in entries if side(e.split("\t", 1)[1]) == "host"]
            _ids[(commit, kind)] = tuple(hashlib.sha256("\n".join(x).encode()).hexdigest() for x in (entries, host))
    return _ids[(commit, kind)]


def same_sources(commit):
    """True if the test sources are the same at commit and at HEAD."""
    a = source_ids(commit)[0]
    return a is not None and a == source_ids("HEAD")[0]


# A campaign summary (records/campaign/...: per board, the runs of a night's campaign counted per mode and library)
# holds no image: its only fields are these, and no image field is anywhere in it. It stands on its commit's records
# that do hold images (the reviewer's ruling (A), 2026-12-06): see summary_stands() in main().
SUMMARY_KEYS = {"board", "campaigns", "commits", "modes", "parts"}
SUMMARY_NEEDS = {"board", "campaigns", "commits", "modes"}
IMAGE_FIELD = re.compile(r'"(?:fw_sha256|image_sha256|images|images_sha256|image_base|elf_sha256|boot_image_sha256)"\s*:')


def is_summary(path):
    """True if the record at path (at HEAD) has the shape of a campaign summary: an object whose keys are of
    SUMMARY_KEYS, with every one of SUMMARY_NEEDS, and no image field anywhere (IMAGE_FIELD). A record that should
    hold an image checksum and lacks one is not of this shape."""
    r = subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{path}"], capture_output=True, text=True)
    if r.returncode != 0 or IMAGE_FIELD.search(r.stdout):
        return False
    try:
        rec = json.loads(r.stdout)
    except ValueError:
        return False
    return isinstance(rec, dict) and SUMMARY_NEEDS <= set(rec) <= SUMMARY_KEYS


def same_host_side(commit):
    """True if the host side of the test sources is the same at commit and at HEAD, or the same but for safe
    additions (B2; the reviewer's ruling (c), 2026-12-06): host files HEAD has that commit has not, and list files of
    lab/tools/append-safe.txt with safe lines appended (safe_addition()). A stress or campaign record stands on it
    (and on the ledger's rebuild of its images); version 2's lists (configs.txt, slots.txt) are host files to it."""
    a = source_ids(commit)[1]
    if a is None:
        return False
    if a == source_ids("HEAD")[1]:
        return True
    ba, bb = blobs(commit), blobs("HEAD")
    for path in set(ba) | set(bb):
        if ba.get(path) == bb.get(path) or (ba.get(path) or bb[path])[0] != "host":
            continue
        if path not in ba or (path in bb and safe_addition(ba, bb, path)):
            continue
        return False
    return True


def kind_side(path, kind):
    """The side of a test source of a kind: "image", "built by" (its
    built_by list), None (documentation) or "host"."""
    bb = KINDS[kind]["built_by"]
    if path in bb or any(b.endswith("/") and path.startswith(b) for b in bb):
        return "built by"
    return side(path)


def crc_side(path):
    return kind_side(path, "crc")


def blobs(commit, kind=None):
    """path -> (side, blob) of the test sources at commit (with a kind of
    KINDS: of that kind, sides by kind_side()); {} if unknown."""
    if kind:
        paths, skip, sd = KINDS[kind]["sources"], KINDS[kind]["not"], (lambda p: kind_side(p, kind))
    else:
        paths, skip, sd = TEST_SOURCES, (), side
    r = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "-z", commit, "--", *paths],
                       capture_output=True, text=True)
    out = {}
    for e in (r.stdout.split("\0") if r.returncode == 0 else []):
        if not e:
            continue
        path = e.split("\t", 1)[1]
        if sd(path) and not path.startswith(skip):
            out[path] = (sd(path), e.split("\t", 1)[0].split()[2])
    return out


def host_fixes():
    """file -> {blob before: blob after} from records/host-fixes.json at
    HEAD. An entry that is not whole, or names a file outside HOST_FIXABLE,
    stops the export."""
    r = subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{HOST_FIXES}"], capture_output=True, text=True)
    steps = {}
    for e in (json.loads(r.stdout).get("fixes", []) if r.returncode == 0 else []):
        if e.get("file") not in HOST_FIXABLE or not all(str(e.get(k, "")).strip() for k in ("from", "to", "what", "numbers", "control")):
            sys.exit(f"{HOST_FIXES}: an entry for {e.get('file')} is not whole or not of a file in HOST_FIXABLE")
        steps.setdefault(e["file"], {})[e["from"]] = e["to"]
    return steps


def safe_addition(a, b, path):
    """path (in both blobs() maps a, at a commit, and b, at HEAD) is a list file of lab/tools/append-safe.txt with only
    safe lines appended (appended_safely(); carry_ok(), (B2))"""
    if path not in append_safe() or a[path][0] != b[path][0]:
        return False
    old, new = blob_bytes(a[path][1]), blob_bytes(b[path][1])
    return old is not None and new is not None and appended_safely(old, new)


def host_fixed(commit):
    """True if the test sources at commit are those of HEAD but for
    recorded host fixes: same image side, the same files, and every
    differing host file leads to HEAD's by the steps of host-fixes.json.
    Safe additions besides (B2): files HEAD has that commit has not, and
    list files with safe lines appended (safe_addition())."""
    a, b = blobs(commit), blobs("HEAD")
    if not a or set(a) - set(b):
        return False
    steps = host_fixes()
    for path in a:
        if a[path] == b[path] or safe_addition(a, b, path):
            continue
        at, seen = a[path][1], set()
        while at != b[path][1] and at in steps.get(path, {}) and at not in seen:
            seen.add(at)
            at = steps[path][at]
        if a[path][0] != "host" or at != b[path][1]:
            return False
    return True


def stress_by_bench_fix(commit, files):
    """True if commit has a stress or campaign record (files: its records' paths, records/...) and one of
    BENCH_ONLY_FIXABLE differs from HEAD's there."""
    if not any(f.startswith(tuple("records/" + p for p in STRESS_RECORDS)) for f, _ in files):
        return False
    a, b = blobs(commit), blobs("HEAD")
    return any(a.get(p) != b.get(p) for p in BENCH_ONLY_FIXABLE)


def v2_host_stands(commit):
    """True if a version 2 record of commit can stand on a rebuild of its
    images: every host-side file that differs from HEAD's is one the images
    are built by (V2_BUILT_BY), or leads to HEAD's by recorded fixes."""
    a, b = blobs(commit), blobs("HEAD")
    if not a:
        return False
    steps = host_fixes()
    for path in set(a) | set(b):
        if a.get(path) == b.get(path) or (a.get(path) or b[path])[0] == "image" or path in V2_BUILT_BY:
            continue
        # a stress test's host file the record's commit did not have, added by a recorded fix from "none"
        # (BENCH_ONLY_FIXABLE; DECISIONS 2026-12-01)
        if path not in a and path in b and path in BENCH_ONLY_FIXABLE and crc_fix_leads(a, b, path):
            continue
        if path not in a or path not in b:
            return False
        at, seen = a[path][1], set()
        while at != b[path][1] and at in steps.get(path, {}) and at not in seen:
            seen.add(at)
            at = steps[path][at]
        if at != b[path][1]:
            return False
    return True


# The "from" of a recorded host fix that adds a host file the record's commit did not have (a kind's check of a
# record written after its series). Only the kinds' rule (crc_host_fixed, crc_host_stands) reads it.
ABSENT = "none"


def crc_fix_leads(a, b, path):
    """True if the blob of path at a (ABSENT if a has no such file) leads to its blob at b by recorded host fixes."""
    steps = host_fixes()
    at, seen = (a[path][1] if path in a else ABSENT), set()
    while at != b[path][1] and at in steps.get(path, {}) and at not in seen:
        seen.add(at)
        at = steps[path][at]
    return at == b[path][1]


def crc_host_fixed(commit, kind="crc"):
    """True if the test sources of a kind (default the CRC kind) at commit
    are those of HEAD but for recorded fixes of host files: the same files,
    and every one that differs is host side and leads to HEAD's by the steps
    of host-fixes.json."""
    a, b = blobs(commit, kind), blobs("HEAD", kind)
    if not a or set(a) - set(b):
        return False
    # safe additions besides (B2): a file HEAD has that commit has not, a list file with safe lines appended
    return all(a.get(p) == b[p] or (p in a and safe_addition(a, b, p))
               or (b[p][0] == "host" and (p not in a or a[p][0] == "host") and crc_fix_leads(a, b, p))
               or p not in a
               for p in b)


def crc_host_stands(commit, kind="crc"):
    """True if a record of a kind (default the CRC kind) of commit can stand
    on a rebuild of its images: every host-side file is HEAD's or leads to
    it by recorded fixes; image files and the files that only build images
    (the kind's built_by) may differ, as the rebuild shows what they build."""
    a, b = blobs(commit, kind), blobs("HEAD", kind)
    if not a:
        return False
    for path in set(a) | set(b):
        if a.get(path) == b.get(path) or (a.get(path) or b[path])[0] in ("image", "built by"):
            continue
        if path not in b or (path in a and a[path][0] != "host") or b[path][0] != "host" or not crc_fix_leads(a, b, path):
            return False
    return True


_blob_text = {}


def blob_bytes(blob):
    if blob not in _blob_text:
        r = subprocess.run(["git", "-C", ROOT, "cat-file", "blob", blob], capture_output=True)
        _blob_text[blob] = r.stdout if r.returncode == 0 else None
    return _blob_text[blob]


_carry = {}
APPEND_SAFE = "lab/tools/append-safe.txt"
_append_safe = []


def append_safe():
    """the list files of lab/tools/append-safe.txt at HEAD (none if it is not there)"""
    if not _append_safe:
        r = subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{APPEND_SAFE}"], capture_output=True, text=True)
        _append_safe.append({l.strip() for l in (r.stdout.splitlines() if r.returncode == 0 else [])
                             if l.strip() and not l.startswith("#")})
    return _append_safe[0]


def appended_safely(old, new):
    """new is old with lines appended (old ends in a newline or is empty), each appended line a comment, empty, or one
    whose first field no line of old has"""
    if not new.startswith(old) or (old and not old.endswith(b"\n")):
        return False
    keys = {l.split()[0] for l in old.decode("utf-8", "replace").splitlines() if l.strip() and not l.lstrip().startswith("#")}
    for l in new[len(old):].decode("utf-8", "replace").splitlines():
        if l.strip() and not l.lstrip().startswith("#") and l.split()[0] in keys:
            return False
    return True


def carry_ok(commit, kind=None):
    """True if HEAD's test sources (of kind, or of the ring buffers and version 2) are those of commit but for safe
    additions (carry-forward, (B2); the owner's decision of 2026-12-05, the reviewer's rulings of 2026-12-06): every test
    source of commit (blobs(): every side but documentation) is at HEAD either the same, or, for a list file of
    lab/tools/append-safe.txt alone (configs.txt, slots.txt, libs.lock), the old text with lines appended, each a comment
    or one with a key (its first field) the old text has not (appended_safely()); a test source at HEAD that the commit
    did not have (a new file) is taken. Anything else (a compiled source, a Makefile or a build script changed in any
    way, appended to or not; a line changed or removed; a key appended again; a file removed, its side changed; the
    commit unknown) is not a safe addition. Equal sources are one too. Such a commit's records stand as those of a
    commit with HEAD's sources (its images are the tree's: SAME_SOURCES and the kinds' lists, which the verify scripts
    and repeat.sh rebuild from the exported tree), and a ledger file made at it holds (carried()). The night run
    rebuilds every image at origin/main and shows one that no longer holds (the delay the owner accepted for errors
    that are not about embargo)."""
    if (commit, kind) not in _carry:
        a, b = blobs(commit, kind), blobs("HEAD", kind)
        ok = bool(a)
        for path, (sd, blob) in (a.items() if ok else ()):
            if b.get(path) == (sd, blob):
                continue
            if path not in b or b[path][0] != sd:
                ok = False
                break
            old, new = blob_bytes(blob), blob_bytes(b[path][1])
            if path not in append_safe() or old is None or new is None or not appended_safely(old, new):
                ok = False
                break
        _carry[(commit, kind)] = ok
    return _carry[(commit, kind)]


def carried(led, kind=None):
    """True if a ledger file made at an earlier commit (its head's "commit") holds at HEAD although the test sources
    differ: its head's checksum ("sources", or "sources_<kind>") is that of the commit it names, and HEAD's sources
    are that commit's but for safe additions (carry_ok()). Otherwise the file's entries are void, as before (a rebuild
    of the kind)."""
    key = "sources_" + kind if kind else "sources"
    c, have = led.get("commit"), led.get(key)
    if not c or not have or source_ids(c, kind)[0] != have:
        return False
    return carry_ok(c, kind)


def ledger_takes(led, kind=None):
    """the entries of this ledger file (of kind, or of the ring buffers and version 2) hold at HEAD: made from HEAD's
    test sources, or carried forward from the commit it was made at (carried())"""
    key = "sources_" + kind if kind else "sources"
    return led.get(key) == source_ids("HEAD", kind)[0] or carried(led, kind)


def ledger(kind=None):
    """Record name -> entry of the ledger at HEAD (its files under records/ledger, lab/tools/ledgerfiles.py; a tree of
    the earlier layout: records/rebuilt.json), each file's entries taken if the file was made from the test sources of
    HEAD, or is carried forward from the commit it was made at (ledger_takes(), carried(); (B2), 2026-12-06). The ring
    buffers' entries are held by the checksum of their sources ("sources"), a kind's of KINDS (named <kind>/...) by
    that of the kind's ("sources_<kind>")."""
    sys.path.insert(0, os.path.join(ROOT, "lab/tools"))
    import ledgerfiles
    out = {}
    for _, led in ledgerfiles.read("HEAD", root=ROOT, held=False):
        recs = led.get("records", {})
        if kind:
            if ledger_takes(led, kind):
                out.update({n: e for n, e in recs.items() if n.startswith(kind + "/")})
        elif ledger_takes(led):
            out.update({n: e for n, e in recs.items() if not n.startswith(tuple(k + "/" for k in KINDS))})
    return out


def archived():
    """Record commit (12 digits) -> [entries of records/archived.json at HEAD]. An entry with "paths"
    (prefixes of record paths under records/, e.g. "crc/nrf5340/") archives only the records of its
    commit under them; the commit's other records are held as if it had no entry (method version 3:
    the records of the boards measured again are archived, those of the other boards stay current)."""
    r = subprocess.run(["git", "-C", ROOT, "show", f"HEAD:{ARCHIVED}"], capture_output=True, text=True)
    out = {}
    for e in (json.loads(r.stdout)["series"] if r.returncode == 0 else []):
        out.setdefault(e["commit"][:12], []).append(e)
    return out


def under(name, entry):
    """True if a record (its path under records/) is one an archive entry covers."""
    return entry.get("paths") is None or name.startswith(tuple(entry["paths"]))


def records_digest(recs):
    """A checksum over a commit's records: their paths and contents."""
    return hashlib.sha256("".join(f"{sha}  {path}\n" for path, sha in sorted(recs)).encode()).hexdigest()


def not_checked(e):
    """why a record the ledger holds as "not checked" stops: its rebuild did not end in a comparison (a library
    fetch that failed is said as such, image-ledger.py FETCH_FAULT); it is not a record HEAD builds another image of"""
    note = " ".join(e.get("note", "").split())
    note = note if len(note) <= 160 else note[:157] + "..."
    if note.startswith("could not fetch the libraries"):
        return f"could not fetch the libraries, so not checked ({LEDGER}): {note[len('could not fetch the libraries: '):]}"
    return f"not checked ({LEDGER}): {note or 'no note'}"


def archive_fault(entry, recs, kind=None):
    """Why the records naming an archived commit cannot pass as that series, or None (a kind of KINDS:
    the test sources of that kind are compared)."""
    a, b = source_ids(entry["commit"], kind)[0], source_ids(entry["exported_from"], kind)[0]
    if a is None or a != b:
        return f"the test sources of its commit are not those of {entry['exported_from'][:12]}, which {ARCHIVED} says it was published from"
    if len(recs) != entry["records"] or records_digest(recs) != entry["records_sha256"]:
        return f"the records are not the ones archived ({len(recs)} now, {entry['records']} in {ARCHIVED}, or a changed file)"
    return None


def lines_of(path):
    with open(os.path.join(ROOT, path)) as fh:
        return [l.strip() for l in fh if l.strip() and not l.lstrip().startswith("#")]


INTERNAL_LIST = "site/internal-paths.txt"
STUBS = "lab/public-stubs/"


def internal_paths():
    """site/internal-paths.txt: (the internal paths, the paths kept public under them ("!PATH"))"""
    lines = lines_of(INTERNAL_LIST) if os.path.exists(os.path.join(ROOT, INTERNAL_LIST)) else []
    return ([p.rstrip("/") for p in lines if not p.startswith("!")], [p[1:].rstrip("/") for p in lines if p.startswith("!")])


def is_internal(f, lists):
    under_ = lambda ps: any(f == p or f.startswith(p + "/") for p in ps)
    return under_(lists[0]) and not under_(lists[1])


def broken_links(md, exported):
    """the relative links of the exported markdown files (path -> text) that name no path of the export:
    [(file, link)]; a site page's link to another page by its name is left to the site build"""
    dirs = set()
    for e in exported:
        d = os.path.dirname(e)
        while d:
            dirs.add(d)
            d = os.path.dirname(d)
    out = []
    for p, text in sorted(md.items()):
        body = re.sub(r"```.*?```", "", text, flags=re.S)   # code blocks hold no links
        for m in re.finditer(r"\]\(([^)\s]+)\)", body):
            t = m.group(1)
            if re.match(r"^[a-z][a-z0-9+.-]*:", t) or t.startswith("#"):
                continue
            if p.startswith("site/content/") and not t.startswith("../"):
                continue
            full = os.path.normpath(os.path.join(os.path.dirname(p), t.split("#")[0]))
            if full not in exported and full not in dirs:
                out.append((p, t))
    return out


# The fast check (lab/tools/test-public-export.sh --fast; the reviewer's go, 2026-12-04): with VL_EXPORT_CACHE=DIR,
# `--check` alone (never an export to OUT_DIR, never --archive-digest) keeps each file's own findings in DIR and takes
# them from there while neither the file nor anything they depend on changed. The findings are made by one scan,
# with the cache and without it (Scanner, fast_scan; the cache only decides whether it runs). What is cached per file:
# the embargoed words found, the session names, the held names, the GPL marks, and for a record what the check reads
# from it (its commits, its checksums). What is never cached, and runs every time: which files are left out, internal
# or stubs (path and lists only), and every check across files (the links, the licence lists, the records' commits
# against HEAD's test sources, the ledger, the archive, the counts).
# The key of a file's entry: the SHA-256 of the bytes this check reads for it, which are the file as committed at
# HEAD (git cat-file; the check never reads a file's content from the working tree or the index, so an uncommitted or
# staged change is read by neither the check nor the key), its path, and RULES.
# RULES (fast_rules, in one place): everything else a file's findings depend on:
FAST_RULE_FILES = ["site/embargo.txt", "site/session-names.txt", HELD_NAMES, "site/embargo_strip.py",
                   "lab/tools/public-export.py"]
#   - the files above, as the check reads them (from the working tree: lines_of, the import of embargo_strip, this
#     script itself, whose lists KINDS, TEST_SOURCES and the rest decide what a record is and what is read from it);
#   - the GPL headers' list at HEAD (gpl_headers(), GPL_HEADERS);
#   - the Python version (sys.version: re, str.lower and json are its own);
#   - every environment variable VL_* but the cache's own (FAST_OWN_ENV): none changes a scan today, and one that
#     does later is covered.
# Not in RULES (step 4 of the fast check, 2026-12-05): site/embargo-paths.txt and INTERNAL_LIST. They decide which
# paths are left out, internal or stubs, which is read from the path and the lists on every run and never cached; a
# file's own findings do not depend on them (the history since 2026-11-28: 25 of the 39 changes of RULES were theirs).
# A change of any of them changes RULES, so no entry of before is found. An entry holds its key; one that does not
# (put under another key) is not used, and counted. VL_EXPORT_CACHE_VERIFY=1: every entry taken from the cache is
# also made again from the file (its whole scan, without the prefilter) and compared; a difference stops the check
# with the path. Within one run the checks across files are memoized, with the cache and without it (memoize: the
# same values, computed once). DIR/runs.log gets a line per run (entries taken, made, refused).
# VL_EXPORT_PREFILTER_VERIFY (prefilter()) only adds a check that stops, so it is the cache's own too.
FAST_OWN_ENV = ("VL_EXPORT_CACHE", "VL_EXPORT_CACHE_VERIFY", "VL_EXPORT_PREFILTER_VERIFY")


def fast_rules(gpl_h):
    parts = []
    for p in FAST_RULE_FILES:
        fp = os.path.join(ROOT, p)
        parts.append([p, hashlib.sha256(open(fp, "rb").read()).hexdigest() if os.path.exists(fp) else None])
    parts.append(["gpl headers at HEAD", [list(h) for h in gpl_h]])
    parts.append(["python", sys.version])
    parts.append(["env", sorted([k, v] for k, v in os.environ.items() if k.startswith("VL_") and k not in FAST_OWN_ENV)])
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def fast_scan(f, raw, words, session, held_re, gpl_h, may_hit=True):
    """A file's own findings (the same order of checks: a file with embargoed words is not looked at further, one
    with session names not for held names, and only a clean file for the rest). The one scan of a file, with the
    cache and without it (Scanner). may_hit=False: the prefilter found none of the three lists in its bytes, so only
    its path is searched for them (prefilter())."""
    data = raw
    try:
        text = data.decode()
    except UnicodeDecodeError:
        text = None
    if text is not None and f.endswith(".md"):
        text = strip_embargo(text)
        data = text.encode()
    body = (text or "") if may_hit else ""
    hay = (f + "\n" + body).lower()
    v = {"hits": sorted({w for w in words if w in hay}), "names": [], "held": []}
    if v["hits"]:
        return v
    v["names"] = [[0, m.group(1)] for m in session.finditer(f)] + [
        [i, m.group(1)] for i, line in enumerate(body.splitlines(), 1) for m in session.finditer(line)]
    if v["names"]:
        return v
    if held_re:
        hh = [[0, m.group(0)] for m in held_re.finditer(f)] + [
            [i, m.group(0)] for i, line in enumerate(body.splitlines(), 1) for m in held_re.finditer(line)]
        v["held"] = hh[:3]
        if hh:
            return v
    v["text"] = text is not None
    if text is None:
        return v
    v["gpl_inc"] = includes_gpl_header(f, text, gpl_h)
    v["gpl_marked"] = gpl_marked(text)
    v["gpl_named"] = sorted(gpl_named(text)) if f == GPL_NOTES else None
    v["md"] = text if f.endswith(".md") else None
    kind = next((k for k, kv in KINDS.items() if f.startswith(kv["records"]) and not f.startswith(kv.get("not_records", ()))), None)
    if kind and f.endswith(".json"):
        rec = json.loads(text)
        c = rec.get("bench_commit") or "unknown"
        v["krec"] = [kind, c[:12], kind_digest(rec, kind), hashlib.sha256(data).hexdigest()]
    elif f.startswith("records/") and f.endswith(".json"):
        found = set()
        for one, many in RECORD_COMMIT.findall(text):
            found.update([one[:12]] if one else re.findall(r"[0-9a-f]{12,40}", many))
        sha = re.search(r'"fw_sha256":\s*"([0-9a-f]{64})"', text)
        name, sha = os.path.basename(f), sha.group(1) if sha else None
        if f.startswith(V2_RECORDS):
            name, sha = f[len("records/"):], v2_images_digest(json.loads(text))
        v["rec"] = {"found": sorted(found), "xcore": bool(re.search(r'"xcore":\s*true', text)), "name": name,
                    "sha": sha, "file_sha": hashlib.sha256(data).hexdigest()}
    return v


def read_head(files):
    """path -> bytes of every file at HEAD, by one git cat-file --batch (the bytes `git show HEAD:path` gives); None
    for an entry that is no file (a submodule): the check stops if it reads one (Scanner.bytes)"""
    out = subprocess.run(["git", "-C", ROOT, "cat-file", "--batch"], input="".join(f"HEAD:{f}\n" for f in files).encode(),
                         capture_output=True, check=True).stdout
    raw, i = {}, 0
    for f in files:
        nl = out.index(b"\n", i)
        head = out[i:nl].split()
        if len(head) != 3 or head[1] != b"blob":
            raw[f] = None
            i = nl + 1 + (int(head[2]) + 1 if len(head) == 3 and head[2].isdigit() else 0)
            continue
        n = int(head[2])
        raw[f] = out[nl + 1:nl + 1 + n]
        i = nl + 1 + n + 1
    return raw


# The prefilter (the reviewer's proposal, 2026-12-04; step 2 of the fast check, 2026-12-05): two `git grep -l` runs
# over HEAD (the bytes the check reads) name the files in which an embargoed word, a session name or a held name can
# stand; only those are searched line by line (fast_scan), every other file only by its path. It must name every
# file in which the exact search finds one (a superset), and does so by these rules:
#   - the embargoed words and the session names as fixed strings, the held names as POSIX extended expressions
#     (held_ere: the same expression where both read it alike, its anchors dropped and its letters in a bracket
#     expression in both cases, so it matches at least where the exact one does; any other syntax: no prefilter),
#     case-insensitive, LC_ALL=C;
#   - a list with a word or pattern outside ASCII or an empty one: no prefilter;
#   - a file with a byte outside ASCII or a NUL byte is always searched (the C locale folds ASCII only, and Python's
#     .lower() and re.I fold a few other letters to ASCII ones);
#   - every line the exact search reads is part of a line grep reads (embargo_strip.py removes or unwraps whole lines
#     and splitlines() splits at more characters than grep), and a fixed string or an expression without anchors
#     that matches within part of a line matches within the line.
# VL_EXPORT_PREFILTER=0: no prefilter (every file searched). VL_EXPORT_PREFILTER_VERIFY=1: every file the prefilter
# leaves out is searched too, and a finding there stops the check with the path.
def held_ere(p):
    """A pattern of site/held-names.txt (Python) as a POSIX ERE that matches at least where it does on ASCII text,
    case-insensitively; None if it uses anything outside the subset both read alike."""
    if not p or not p.isascii() or any(c < " " or c == "\x7f" for c in p):
        return None
    out, i, n, atom = [], 0, len(p), False
    while i < n:
        c = p[i]
        if c == "\\":
            if i + 1 >= n or p[i + 1] not in ".[](){}*+?|^$\\":
                return None
            out.append(p[i:i + 2])
            i, atom = i + 2, True
        elif c == "[":
            j, neg = i + 1, ""
            if j < n and p[j] == "^":
                j, neg = j + 1, "^"
            k = p.find("]", j)
            body = p[j:k] if k > j else ""
            if not body or "\\" in body or "[" in body:
                return None
            items, m = [], 0
            while m < len(body):
                if m + 2 < len(body) and body[m + 1] == "-":
                    a, b = body[m], body[m + 2]
                    letters = any(chr(x).isalpha() for x in range(ord(a), ord(b) + 1))
                    if a > b or (letters and not ((a.islower() and b.islower()) or (a.isupper() and b.isupper()))):
                        return None
                    items.append(f"{a}-{b}" + (f"{a.swapcase()}-{b.swapcase()}" if letters else ""))
                    m += 3
                else:
                    ch = body[m]
                    if ch == "-" and 0 < m < len(body) - 1:   # a literal "-" first or last only
                        return None
                    items.append(ch + (ch.swapcase() if ch.isalpha() else ""))
                    m += 1
            out.append("[" + neg + "".join(items) + "]")
            i, atom = k + 1, True
        elif c == "(":
            if i + 1 < n and p[i + 1] in "?)|":
                return None
            out.append(c)
            i, atom = i + 1, False
        elif c == ")":
            if out and out[-1] == "|":
                return None
            out.append(c)
            i, atom = i + 1, True
        elif c == "|":
            if not out or out[-1] in ("(", "|") or i + 1 >= n:
                return None
            out.append(c)
            i, atom = i + 1, False
        elif c in "*+?":
            if not atom:
                return None
            out.append(c)
            i, atom = i + 1, False
        elif c == "{":
            m = re.match(r"\{(\d+)(,\d*)?\}", p[i:])
            if not m or not atom:
                return None
            out.append(m.group(0))
            i, atom = i + len(m.group(0)), False
        elif c == "}":
            return None
        elif c in "^$":   # an anchor matches an empty string at a place: .? matches one anywhere
            out.append(".?")
            i, atom = i + 1, False
        else:
            out.append(c)
            i, atom = i + 1, True
    return "".join(out)


def prefilter(raw, words, session_words, held_pats):
    """The files of raw (path -> bytes) that the exact search must read (above); None: all of them."""
    if os.environ.get("VL_EXPORT_PREFILTER") == "0":
        return None
    fixed = list(words) + [w.lower() for w in session_words]
    ere = [held_ere(p) for p in held_pats]
    if any(not w or not w.isascii() or "\n" in w for w in fixed) or None in ere:
        return None
    cands = {f for f, b in raw.items() if b is not None and (not b.isascii() or b"\0" in b)}
    import tempfile
    for flag, pats in (("-F", fixed), ("-E", ere)):
        if not pats:
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".pat") as fh:
            fh.write("".join(x + "\n" for x in pats))
            fh.flush()
            r = subprocess.run(["git", "-C", ROOT, "-c", "grep.fullName=false", "grep", "--no-color", "-z", "-l", "-i",
                                flag, "-f", fh.name, "HEAD", "--"], capture_output=True, env={**os.environ, "LC_ALL": "C"})
        if r.returncode not in (0, 1):
            return None
        cands.update(x.decode()[len("HEAD:"):] for x in r.stdout.split(b"\0") if x)
    return cands


class Scanner:
    """The one scan of the files of HEAD (fast_scan), with the cache (FastScan) and without it: their bytes read once
    (read_head), the prefilter's candidates, findings as stored (JSON: lists, not tuples)."""

    def __init__(self, files, words, session_words, session, held_pats, held_re, gpl_h):
        self.raw = read_head(files)
        self.args = (words, session, held_re, gpl_h)
        self.lists = (words, session_words, held_pats)
        self.cands, self.done = None, False
        self.verify = os.environ.get("VL_EXPORT_PREFILTER_VERIFY") == "1"
        self.searched = self.skipped = 0

    def bytes(self, f):
        raw = self.raw.get(f)
        if raw is None:
            sys.exit(f"HEAD:{f} is not a file")
        return raw

    def scan(self, f, full=False):
        if not self.done:   # once, at the first file scanned (a check whose files all come from the cache needs none)
            self.cands, self.done = prefilter(self.raw, *self.lists), True
        raw = self.bytes(f)
        may_hit = full or self.cands is None or f in self.cands
        v = json.loads(json.dumps(fast_scan(f, raw, *self.args, may_hit=may_hit)))
        if not may_hit and self.verify and json.loads(json.dumps(fast_scan(f, raw, *self.args))) != v:
            sys.exit(f"prefilter: {f}: the whole search finds what the prefilter missed (VL_EXPORT_PREFILTER_VERIFY)")
        self.searched += may_hit
        self.skipped += not may_hit
        return v


class FastScan:
    """The per-file cache of the fast check (above): DIR/files.json, {"by_rules": {RULES: {key: {"key": key, "v":
    findings}}}, "order": [RULES, ...]}, the entries of the four latest RULES kept."""

    def __init__(self, d, scanner, gpl_h):
        self.dir, self.scanner = os.path.abspath(d), scanner
        os.makedirs(self.dir, exist_ok=True)
        self.path = os.path.join(self.dir, "files.json")
        try:
            self.store = json.load(open(self.path))
        except (OSError, ValueError):
            self.store = {}
        if not isinstance(self.store, dict):
            self.store = {}
        self.rules = fast_rules(gpl_h)
        by = self.store.get("by_rules") if isinstance(self.store.get("by_rules"), dict) else {}
        order = [r for r in self.store.get("order", []) if r != self.rules and r in by][-3:] + [self.rules]
        self.store = {"order": order, "by_rules": {r: by.get(r, {}) for r in order}}
        self.mine = self.store["by_rules"][self.rules]
        self.verify = os.environ.get("VL_EXPORT_CACHE_VERIFY") == "1"
        self.taken = self.made = self.refused = self.verified = 0

    def value(self, f):
        raw = self.scanner.bytes(f)
        key = hashlib.sha256(json.dumps([self.rules, f, hashlib.sha256(raw).hexdigest()]).encode()).hexdigest()
        e = self.mine.get(key)
        if e is not None and (not isinstance(e, dict) or e.get("key") != key or "v" not in e):
            self.refused += 1
            e = None
        if e is not None:
            self.taken += 1
            if self.verify:   # made again without the prefilter: the file's whole scan
                fresh = self.scanner.scan(f, full=True)
                if fresh != e["v"]:
                    sys.exit(f"export cache: {f}: the cached findings differ from the file's own (VL_EXPORT_CACHE_VERIFY)")
                self.verified += 1
            return e["v"]
        v = self.scanner.scan(f)
        self.mine[key] = {"key": key, "v": v}
        self.made += 1
        return v

    def save(self):
        if self.made or self.refused:
            tmp = f"{self.path}.{os.getpid()}"
            with open(tmp, "w") as fh:
                json.dump(self.store, fh)
            os.replace(tmp, self.path)
        with open(os.path.join(self.dir, "runs.log"), "a") as fh:
            fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} rules {self.rules[:12]}: {self.taken} taken"
                     f"{f' ({self.verified} verified)' if self.verify else ''}, {self.made} made, {self.refused} refused\n")


def memoize():
    """the checks across files that are functions of (commit, kind) at one HEAD: each computed once in a run, with
    the cache and without it"""
    import functools
    for n in ("blobs", "host_fixes", "xcore_ids", "host_fixed", "v2_host_stands", "crc_host_fixed", "crc_host_stands"):
        globals()[n] = functools.lru_cache(maxsize=None)(globals()[n])


def main():
    check_only = sys.argv[1:] == ["--check"]
    digest_of = sys.argv[2][:12] if len(sys.argv) >= 3 and sys.argv[1] == "--archive-digest" else None
    check_only = check_only or bool(digest_of)
    if not check_only and (len(sys.argv) != 2 or sys.argv[1].startswith("-")):
        sys.exit(__doc__)   # also for --help: an option is never taken as OUT_DIR
    out = None if check_only else os.path.abspath(sys.argv[1])
    if out and os.path.exists(out):
        sys.exit(f"{out} exists")
    if out:   # the export test's cache of rebuild results (image-ledger.py --test-cache) is never exported
        sys.path.insert(0, os.path.join(ROOT, "lab/tools"))
        import ledgerfiles
        cached = [f for f, led in ledgerfiles.read("HEAD", root=ROOT) if "cache_used" in led]
        if cached:
            sys.exit(f"the ledger at HEAD was made with the export test's cache (cache_used, {cached[0]}): no export; "
                     "make it again without it")
    words = [w.lower() for w in lines_of("site/embargo.txt")]
    skip = [p.rstrip("/") for p in lines_of("site/embargo-paths.txt")]
    # session names: whole words, case-insensitive (site/session-names.txt, one per line)
    session_words = lines_of("site/session-names.txt")
    session = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(re.escape(w) for w in session_words)
                         + r")(?![A-Za-z0-9_])", re.I)
    # the held configurations' names (site/held-names.txt: extended regular expressions, case-insensitive): none in a
    # file or a file name that would be exported
    held_pats = lines_of(HELD_NAMES) if os.path.exists(os.path.join(ROOT, HELD_NAMES)) else []
    held_re = re.compile("|".join(f"(?:{p})" for p in held_pats), re.I) if held_pats else None
    held_hits = []   # (file, line or 0 for the file name, the text)
    named = []   # (file, line or 0 for the file name, the word)
    files = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "--name-only", "-z", "HEAD"], capture_output=True, check=True,
                           text=True).stdout.split("\0")
    bad, kept, left_out = [], 0, 0
    lic, gpl_files, gpl_listed = [], set(), set()   # the licence check (GPL_HEADERS)
    gpl_h = gpl_headers()
    lists, n_internal, stubs, bad_stubs = internal_paths(), 0, [], []
    md, exported = {}, set()   # exported markdown: path -> text (for the link check); every exported path
    rec_commits = {}   # commit named by a record under records/ -> the records' (file name, fw_sha256)
    rec_files = {}     # the same commit -> the records' (path, checksum of the file)
    xcore_commits = set()   # commits named by a record of a two-core run (per_lib.xcore; XCORE_HOST)
    k_commits = {k: {} for k in KINDS}   # kind -> commit named by a record under its records -> (name, digest)
    k_files = {k: {} for k in KINDS}     # kind -> the same commit -> (file, its SHA-256), for an archived series
    memoize()
    scanner = Scanner([f for f in files if f], words, session_words, session, held_pats, held_re, gpl_h)
    fast = None
    if os.environ.get("VL_EXPORT_CACHE") and check_only and not digest_of:   # the fast check (above main())
        fast = FastScan(os.environ["VL_EXPORT_CACHE"], scanner, gpl_h)
    for f in filter(None, files):
        if any(f == p or f.startswith(p + "/") for p in skip):
            left_out += 1
            continue
        dest = f   # the path the file is exported at: a stub's is the path it stands for
        if f.startswith(STUBS):
            dest = f[len(STUBS):]
            if not is_internal(dest, lists) or dest.startswith(STUBS):
                bad_stubs.append(f)
                continue
            stubs.append(dest)
        elif is_internal(f, lists):
            n_internal += 1
            continue
        v = fast.value(f) if fast else scanner.scan(f)   # the file's own findings (fast_scan)
        if v["hits"]:
            bad.append((f, v["hits"]))
            continue
        if v["names"]:
            named += [(f, i, w) for i, w in v["names"]]
            continue
        if held_re and v["held"]:
            held_hits += [(f, i, w) for i, w in v["held"]]
            continue
        kept += 1
        if v["text"]:
            if v["gpl_inc"] and not v["gpl_marked"]:
                lic.append(f"{f}: includes a GPL-3.0-only header ({GPL_HEADERS}) without the line "
                           "SPDX-License-Identifier: GPL-3.0-only")
            if v["gpl_marked"]:
                gpl_files.add(dest)
            if f == GPL_NOTES:
                gpl_listed = set(v["gpl_named"])
            if "krec" in v:
                kind, c12, digest, fsha = v["krec"]
                k_commits[kind].setdefault(c12, []).append((f[len("records/"):], digest))
                k_files[kind].setdefault(c12, []).append((f, fsha))
            elif "rec" in v:   # a record under records/ of no kind (version 2: named by its path, held by its images)
                r = v["rec"]
                if r["xcore"]:
                    xcore_commits.update(c[:12] for c in r["found"])
                for c in r["found"]:
                    rec_commits.setdefault(c[:12], []).append((r["name"], r["sha"]))
                    rec_files.setdefault(c[:12], []).append((f, r["file_sha"]))
        exported.add(dest)
        md_text = v["md"] if v["text"] and f.endswith(".md") else None   # the markdown as exported (embargo_strip)
        if md_text is not None and dest.endswith(".md"):
            md[dest] = md_text
        if out:
            dst = os.path.join(out, dest)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as fh:
                fh.write(md_text.encode() if md_text is not None else scanner.bytes(f))
            mode = os.stat(os.path.join(ROOT, f)).st_mode if os.path.exists(os.path.join(ROOT, f)) else 0o644
            os.chmod(dst, mode & 0o777)
    if fast:
        fast.save()
    lic += [f"{f}: GPL-3.0-only, but not named in {GPL_NOTES}" for f in sorted(gpl_files - gpl_listed)]
    lic += [f"{f}: named in {GPL_NOTES}, but not exported with the line SPDX-License-Identifier: GPL-3.0-only"
            for f in sorted(gpl_listed - gpl_files)]
    # (same test sources, or the same but for safe additions: carry_ok(), (B2))
    same = sorted(c for c in rec_commits if same_sources(c) or (source_ids(c)[0] is not None and carry_ok(c)))
    # a commit with stress or campaign records is not passed through a fix that counts towards benchmark records
    # only (BENCH_ONLY_FIXABLE): its records then go the way of a commit with other test sources, and stop
    fixed = sorted(c for c in set(rec_commits) - set(same) if host_fixed(c) and not stress_by_bench_fix(c, rec_files.get(c, [])))
    n_fixed = sum(len(rec_commits[c]) for c in fixed)
    same = sorted(same + fixed)
    # a commit with records of a two-core run stands only with HEAD's two-core copies (XCORE_HOST)
    x_bad = {c for c in xcore_commits if xcore_ids(c) is None or xcore_ids(c) != xcore_ids("HEAD")}
    same = [c for c in same if c not in x_bad]
    # records that stand by safe additions alone (carry_ok()), counted in the summary
    n_added = sum(len(rec_commits[c]) for c in same if c not in fixed and not same_sources(c))
    led = ledger()
    if digest_of:
        pre = tuple(sys.argv[3:])
        recs = [x for x in rec_files.get(digest_of, []) + sum((v.get(digest_of, []) for v in k_files.values()), [])
                if not pre or x[0][len("records/"):].startswith(pre)]
        print(json.dumps({"commit": digest_of, "records": len(recs), "records_sha256": records_digest(recs)}, indent=1))
        return
    arch, n_arch = archived(), {}
    rebuilt, other = 0, {}   # other: commit -> [(record, why not)]
    n_summary = 0   # campaign summaries that stand on their commit's rebuilt records
    for c in sorted(set(rec_commits) - set(same)):
        rest = rec_commits[c]
        for entry in arch.get(c, []):
            mine = [(n, s) for n, s in rest if under(n, entry)]
            files = [(f, h) for f, h in rec_files[c] if under(f[len("records/"):], entry)]
            # an entry none of whose records is in the tree any more: the series lives in the public history
            # its entry names (method version 3: the measured-again boards' records replaced at their paths)
            why = archive_fault(entry, files) if files else None
            if why is None:
                n_arch.update({entry["name"]: n_arch.get(entry["name"], 0) + len(files)} if files else {})
            else:
                other.setdefault(c, []).extend((name, why) for name, _ in mine)
            rest = [(n, s) for n, s in rest if not under(n, entry)]
        def stands(name, sha):   # a record with an image checksum that stands on a matching ledger entry
            e, v2 = led.get(name), name.startswith(V2_RECORDS[len("records/"):])
            return e is not None and e.get("images_sha256" if v2 else "fw_sha256") == sha and e.get("result") == "match"
        # a campaign summary of this commit stands only if the commit has at least one record with an image checksum
        # and every one of them stands (the reviewer's ruling (A), 2026-12-06)
        with_sha = [(n, s) for n, s in rest if s is not None]
        all_stand = bool(with_sha) and all(stands(n, s) for n, s in with_sha)
        # ... and when each of those that do not stand is "not checked" for a library fetch that failed (its own
        # checksum on the ledger), the summary's reason says so; it stops all the same
        def fetch_failed(name, sha):
            e = led.get(name)
            return e is not None and e.get("images_sha256" if name.startswith(V2_RECORDS[len("records/"):]) else "fw_sha256") == sha \
                and e.get("result") == "not checked" and e.get("note", "").startswith("could not fetch the libraries")
        fetch_only = not all_stand and bool(with_sha) and all(fetch_failed(n, s) for n, s in with_sha if not stands(n, s))
        path_of = {n: f for (n, _), (f, _) in zip(rec_commits[c], rec_files[c])}
        for name, sha in rest:
            e = led.get(name)
            v2 = name.startswith(V2_RECORDS[len("records/"):])
            if c in x_bad:
                why = "the two-core copies (*_xcore, XCORE_HOST) at that commit are not those of HEAD"
            elif not (v2_host_stands(c) if v2 else same_host_side(c)):
                why = "the scripts and judges at that commit are not those of HEAD (or the commit is unknown)"
            elif sha is None and is_summary(path_of.get(name, "")):
                if all_stand:
                    n_summary += 1
                    continue
                why = ("a campaign summary of a commit " + ("none of whose records holds an image checksum" if not with_sha
                       else "whose records with an image checksum do not all stand on the rebuild ledger"))
                if fetch_only:
                    why = ("could not fetch the libraries, so a campaign summary of a commit whose records with an image "
                           "checksum could not all be checked")
            elif sha is None:
                why = "it has no image checksum, so it is made again when the sources change"
            elif e is None:
                why = f"no rebuild from the sources of HEAD in {LEDGER} (lab/tools/image-ledger.py)"
            elif e.get("images_sha256" if v2 else "fw_sha256") != sha:
                why = f"{LEDGER} holds another checksum for it"
            elif e.get("result") == "not checked":
                why = not_checked(e)
            elif e.get("result") != "match":
                why = "HEAD builds another image" + (f" (libraries {', '.join(e['libs_differ'])})" if e.get("libs_differ") else "")
            else:
                rebuilt += 1
                continue
            other.setdefault(c, []).append((name, why))
    k_same, k_rebuilt, k_other = {}, {}, {}   # kind -> commits; records rebuilt; commit -> [(record, why not)]
    k_added = {}   # kind -> records that stand by safe additions alone (carry_ok())
    for kind, kv in KINDS.items():
        commits, kfiles = k_commits[kind], k_files[kind]
        same_k = sorted(c for c in commits if source_ids(c, kind)[0] is not None
                        and (source_ids(c, kind)[0] == source_ids("HEAD", kind)[0] or carry_ok(c, kind)))
        k_added[kind] = sum(len(commits[c]) for c in same_k if source_ids(c, kind)[0] != source_ids("HEAD", kind)[0])
        fixed_k = sorted(c for c in set(commits) - set(same_k) if crc_host_fixed(c, kind))
        k_same[kind] = same_k = sorted(same_k + fixed_k)
        led_k, k_rebuilt[kind], other_k = ledger(kind), 0, {}
        k_other[kind] = other_k
        for c in sorted(set(commits) - set(same_k)):
            rest = commits[c]
            for entry in arch.get(c, []):
                mine = [(n, d) for n, d in rest if under(n, entry)]
                files = [(f, h) for f, h in kfiles[c] if under(f[len("records/"):], entry)]
                why = archive_fault(entry, files, kind) if files else None
                if why is None:
                    n_arch.update({entry["name"]: n_arch.get(entry["name"], 0) + len(files)} if files else {})
                else:
                    other_k.setdefault(c, []).extend((name, why) for name, _ in mine)
                rest = [(n, d) for n, d in rest if not under(n, entry)]
            for name, digest in rest:
                e = led_k.get(name)
                if not crc_host_stands(c, kind):
                    why = f"the host side of the {kv['name']} kind at that commit is not that of HEAD (or the commit is unknown)"
                elif not kv.get("verify"):
                    why = (f"the {kv['name']} kind has no check of a record yet (no rebuild script), "
                           f"so no rebuild in {LEDGER} can hold it")
                elif digest is None:
                    why = "the record has no image checksums"
                elif e is None:
                    why = f"no rebuild from the sources of HEAD in {LEDGER} (lab/tools/image-ledger.py)"
                elif e.get("images_sha256") != digest:
                    why = f"{LEDGER} holds another checksum for it"
                elif e.get("result") == "not checked":
                    why = not_checked(e)
                elif e.get("result") != "match":
                    why = "HEAD builds another image"
                else:
                    k_rebuilt[kind] += 1
                    continue
                other_k.setdefault(c, []).append((name, why))
    n_other = sum(len(v) for v in other.values()) + sum(len(v) for o in k_other.values() for v in o.values())
    # the files the export writes itself are paths of the export too
    broken = broken_links(md, exported | {"EXPORTED_FROM", "SAME_SOURCES"} | {kv["same"] for kv in KINDS.values()})
    print(f"{kept} files clean, {left_out} left out by path, {n_internal} internal ({len(stubs)} stubs in their place), "
          f"{len(broken)} links to paths not in the export, {len(bad)} with embargoed words, "
          f"{len({f for f, _, _ in named})} with session names, {len({f for f, _, _ in held_hits})} with held names, "
          f"{len(lic)} licence problems, "
          f"{n_other} records that cannot be rebuilt from this tree"
          + (f" ({rebuilt} of other commits whose image this tree builds)" if rebuilt else "")
          + (f", {n_summary} campaign summaries of such commits (every record of theirs with an image stands)"
             if n_summary else "")
          + (f", {n_fixed} records made before a recorded host fix" if n_fixed else "")
          + (f", {n_added} records at sources with additions only" if n_added else "")
          + "".join(f", {n} records of the archived series \"{name}\"" for name, n in sorted(n_arch.items()))
          + "".join((f", {sum(len(k_commits[k][c]) for c in k_same[k])} {v['name']} records" if k_commits[k] else "")
                    + (" (" + "; ".join(([f"{k_added[k]} of them at sources with additions only"] if k_added[k] else [])
                                        + ([f"{k_rebuilt[k]} more of other commits whose images this tree builds"]
                                           if k_rebuilt[k] else [])) + ")" if k_added[k] or k_rebuilt[k] else "")
                    for k, v in KINDS.items()))
    for f, hits in bad:
        print(f"  EMBARGO: {f}: {', '.join(hits)}")
    for f, i, w in named:
        print(f"  SESSION NAME: {f}:{i}: {w}" if i else f"  SESSION NAME: {f} (its name): {w}")
    for c, recs in other.items():
        print(f"  RECORDS: {len(recs)} under records/ name commit {c}, whose test sources "
              f"({', '.join(TEST_SOURCES)}) are not those of HEAD:")
        whys = {}
        for name, why in recs:
            whys.setdefault(why, []).append(name)
        for why, names in whys.items():
            print(f"    {len(names)}: {why}: {', '.join(names[:8])}{' ...' if len(names) > 8 else ''}")
    for kind, kv in KINDS.items():
        for c, recs in sorted(k_other[kind].items()):
            print(f"  RECORDS: {len(recs)} under {kv['records']} name commit {c}, whose test sources of the {kv['name']} kind "
                  f"are not those of HEAD (or the commit is unknown):")
            whys = {}
            for name, why in recs:
                whys.setdefault(why, []).append(name)
            for why, names in whys.items():
                print(f"    {len(names)}: {why}: {', '.join(names[:8])}{' ...' if len(names) > 8 else ''}")
    for f, i, w in held_hits:
        print(f"  HELD NAME: {f}:{i}: {w}" if i else f"  HELD NAME: {f} (its name): {w}")
    for x in lic:
        print(f"  LICENCE: {x}")
    for f in bad_stubs:
        print(f"  STUB: {f}: stands for {f[len(STUBS):]}, which is not an internal path ({INTERNAL_LIST})")
    for f, t in broken:
        full = os.path.normpath(os.path.join(os.path.dirname(f), t.split("#")[0]))
        print(f"  LINK: {f}: {t}: " + ("an internal path without a stub" if is_internal(full, lists) else "not in the export"))
    if bad or named or other or any(k_other.values()) or bad_stubs or broken or lic or held_hits:
        if out:
            print(f"export refused; {out} is incomplete, delete it")
        sys.exit(1)
    if out:
        # The commit the tree is taken from: lab/tools/verify-build.sh rebuilds
        # the records of this commit from a tree without history.
        head = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, check=True,
                              text=True).stdout.strip()
        with open(os.path.join(out, "EXPORTED_FROM"), "w") as fh:
            fh.write(head + "\n")
        # The records' own commits: same test sources as HEAD, or the same
        # but for recorded host fixes (checked above), or but for safe
        # additions (carry_ok(), (B2)): the commits whose records this tree
        # rebuilds as they are.
        with open(os.path.join(out, "SAME_SOURCES"), "w") as fh:
            fh.write("".join(c + "\n" for c in same))
        for kind, kv in KINDS.items():
            if k_commits[kind]:
                with open(os.path.join(out, kv["same"]), "w") as fh:
                    fh.write("".join(c + "\n" for c in k_same[kind]))


if __name__ == "__main__":
    main()
