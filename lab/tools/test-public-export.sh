#!/bin/bash
# A test of public-export.py's rule for the test sources of three kinds (the
# ring buffers, records under records/ but records/crc and records/pools; the
# CRC kind, records/crc; the pools kind, records/pools): in a throwaway clone
# of this repository's HEAD, a made-up CRC record and a made-up pools record
# (test values, no measurement) are committed, then one file is changed per
# case and the export check must stop exactly the records it should.
#   bash lab/tools/test-public-export.sh      exit 0: every case as expected
#   bash lab/tools/test-public-export.sh --quick   without the CRC ledger cases
#   bash lab/tools/test-public-export.sh [--quick] --fast   the fast check (the reviewer, 2026-12-04): every
#       public-export.py --check of the cases with the export's per-file cache (VL_EXPORT_CACHE, in the clone's
#       directory: public-export.py, above main()), and the ledger cases with a ledger cache kept across runs
#       (VL_TEST_LEDGER_CACHE, default ~/vl-scratch/ledger-cache) and without the case "the cache, off"; plus the
#       cases of the cache itself (a rule list changed: no cached finding survives; what the check reads is HEAD's).
#       Without --fast (the slow run, the last check before a publication with new numbers) nothing of it is used,
#       and the ledger cache is the clone's own. VL_FAST_PROOF=1 (with --fast): every check is also made without the
#       cache, and the two outputs and exit codes must be the same (the proof run); VL_EXPORT_CACHE_VERIFY=1 checks
#       every cached finding against the file's own. At the end: the ledger entries taken from the cache and rebuilt.
# The CRC ledger cases (method.html#log-2026-11-22-same-image, the same-image rule for the CRC
# kind) build the NUCLEO-G0B1RE's CRC images in the clone in the toolchain
# image (podman), at nice 10 on four CPUs (0-3): once for two made-up records
# (lab/tools/test-crc-records.py: a build's checksums, no measurement) and
# once per ledger image-ledger.py makes. The cases run with the tree's real
# CRC records beside the made-up ones (the two made-up records replace two
# real ones of that board), and what is expected is counted from the clone's
# records; a ledger then rebuilds the images of every board that has CRC
# records (six). The records of a commit with other test sources are held by
# the ledger, which is held by the checksum of HEAD's test sources (the host
# side included): after a recorded host fix exactly those records stop until
# the ledger is made again, and the two host-fix cases test both steps. A
# full run makes the ledger four times and took about 32 minutes
# (2026-11-26, 1925 s on this host with 221 CRC records); since method
# version 3 it also rebuilds the 176 version 2 records of the boards not
# measured again, each time, and takes over an hour. --quick: a few seconds. The libraries are copied from
# VL_CRC_LIBS_FROM_HOST (default ~/vl-next/kind-crc) and checked out at
# their pins.
# The rebuilds take their libraries from a local mirror only
# (lab/tools/lib-mirror.py, VL_LIB_MIRROR, default ~/vl-scratch/lib-mirror):
# it is filled before the first case (the network only for a pin it lacks;
# if a pin cannot be fetched the test stops there, "could not fetch"), and
# from then on git may use no other transport than file (GIT_ALLOW_PROTOCOL),
# so a network fault cannot change a case's verdict. A last case shuts the
# mirror off with no library at hand: every rebuild of the ledger fails at its
# fetch, and the held records must stop as "could not fetch", never as
# records HEAD builds another image of.
# The full run needs NRF5_SDK (the nRF5 SDK's zip, nrf5-sdk.lock) while the tree has nRF5340 bench-v2 records; without
# it the test stops at once (exit 2).
# Nothing of this repository is changed; the clone is deleted at the end.
set -uo pipefail
export LC_ALL=C
_vars0=$(compgen -v)   # the shell's own variables: the parallel units (EXPORT_TEST_JOBS, below) get the others
SELF=$(cd "$(dirname "$0")" && pwd)/$(basename "$0")
REPO=$(cd "$(dirname "$0")/../.." && pwd)
QUICK=0 FAST=0
for a in "$@"; do
    case $a in --quick) QUICK=1 ;; --fast) FAST=1 ;; *) sed -n '2,20p' "$0" >&2; exit 2 ;; esac
done
unset VL_EXPORT_CACHE   # set below for --fast only
# the slow run checks the prefilter on every check: a file it leaves out is searched too (public-export.py
# prefilter(); the reviewer, 2026-12-05)
if [ "$FAST" != 1 ]; then export VL_EXPORT_PREFILTER_VERIFY=1; else unset VL_EXPORT_PREFILTER_VERIFY; fi
# the full run makes ledgers that rebuild the nRF5340's version 2 records, which need the nRF5 SDK: without it they
# all end "not checked" and the ledger cases fail after an hour (2026-11-30), so refuse at once
if [ "$QUICK" != 1 ] && [ -z "${NRF5_SDK:-}" ] && [ -n "$(git -C "$REPO" ls-files records/bench-v2/nrf5340 | head -1)" ]; then
    echo "NRF5_SDK is not set and the tree has nRF5340 bench-v2 records: set NRF5_SDK=path/to/the/zip (nrf5-sdk.lock), or run --quick" >&2
    exit 2
fi
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-export-test.XXXXXX")
trap 'rm -rf "${T:?}"' EXIT
[ "$FAST" = 1 ] && export VL_EXPORT_CACHE=$T/export-cache
# public-export.py --check, with the cache when --fast; VL_FAST_PROOF=1: the same check without the cache too, the
# outputs and exit codes compared (a difference is written to $T/proof-diff and fails the run at its end)
pe_check() {
    local o r o2 r2
    o=$(python3 lab/tools/public-export.py --check 2>&1); r=$?
    if [ "$FAST" = 1 ] && [ "${VL_FAST_PROOF:-0}" = 1 ]; then
        o2=$(VL_EXPORT_CACHE= python3 lab/tools/public-export.py --check 2>&1); r2=$?
        echo x >> "$T/proof-n"
        if [ "$o" != "$o2" ] || [ "$r" != "$r2" ]; then
            { echo "at $(git log -1 --format=%s): rc $r (cache) / $r2 (none)"; diff <(echo "$o") <(echo "$o2") | head -n 12; } >> "$T/proof-diff"
        fi
    fi
    printf '%s\n' "$o"
    return "$r"
}
git clone -q "$REPO" "$T/r" && cd "$T/r" || exit 2
git checkout -q "$(git -C "$REPO" rev-parse HEAD)"
git config user.name test && git config user.email test@invalid
src=$(git rev-parse HEAD)
# the ledger as one JSON: the head of its files and the entries of them all (led_json all) or of the shown ones
# (led_json shown); its files per unit since 2026-12-04 (lab/tools/ledgerfiles.py)
led_json() { python3 -I - "$1" <<'PY'
import json, sys
sys.path.insert(0, "lab/tools")
import ledgerfiles
files = ledgerfiles.read(None, held=sys.argv[1] == "all")
head = {k: v for k, v in files[0][1].items() if k != "records"} if files else {}
print(json.dumps(dict(head, records=ledgerfiles.union(None, held=sys.argv[1] == "all"))))
PY
}

mkdir -p records/crc/stm32g474
printf '{\n "schema": "crc-bench/1",\n "adapter": "adapter_test",\n "bench_commit": "%s",\n "images": []\n}\n' "$src" \
    > records/crc/stm32g474/adapter_test.json
mkdir -p records/pools/stm32g474
printf '{\n "schema": "pools-bench/1",\n "adapter": "adapter_test",\n "bench_commit": "%s",\n "images": []\n}\n' "$src" \
    > records/pools/stm32g474/adapter_test.json
# and a made-up record of the timers concurrency series (timers-isr/1, the fields isr_images_digest reads), in its
# bundle's directory as records.py writes them (records/timers-isr/<bundle>/<board>/)
mkdir -p records/timers-isr/400/stm32g474
printf '{\n "schema": "timers-isr/1",\n "adapter": "adapter_test",\n "bench_commit": "%s",\n "image_base": "0x08015000",\n "image_sha256": "%s",\n "boot_image_sha256": "%s",\n "bundle": 400,\n "bundle_sha256": "%s",\n "toolchain_image": "verified-libs/toolchain:2026-11-13"\n}\n' \
    "$src" "$(printf 0%.0s {1..64})" "$(printf 1%.0s {1..64})" "$(printf 2%.0s {1..64})" > records/timers-isr/400/stm32g474/adapter_test.json
# and one of the timers kind's one-context series (timers-bench/1, records/timers/<board>/)
mkdir -p records/timers/stm32g474
printf '{\n "schema": "timers-bench/1",\n "adapter": "adapter_test",\n "bench_commit": "%s",\n "images": []\n}\n' "$src" \
    > records/timers/stm32g474/adapter_test.json
# and one of the Protocol Buffers kind (protobuf-bench/1, records/protobuf/<board>/, the fields its digest reads)
mkdir -p records/protobuf/stm32g474
printf '{\n "schema": "protobuf-bench/1",\n "adapter": "pb_test",\n "bench_commit": "%s",\n "fixed_sha256": "%s",\n "boot_image_sha256": "%s",\n "toolchain_image": "verified-libs/toolchain:2026-11-29",\n "layout": "fixed, placement, adapter, far, library",\n "images": []\n}\n' \
    "$src" "$(printf 3%.0s {1..64})" "$(printf 4%.0s {1..64})" > records/protobuf/stm32g474/pb_test.json
# made-up held names and embargoed words for the cases below (the reviewer, 2026-12-04): the cases never read today's
# lists, which change with every hold, so a hold can neither hide a case nor make one fail
# (a made-up held unit in units/status.tsv, the hold lists written from it by lab/tools/units.py)
# (the words are put together here, so that this file, which is exported, holds none of them as it stands)
mh="vlheld""testlib"; mh2="pb_vlheld""test"; me1="vlembargo""testone"; me2="vlembargo""testtwo"
printf 'test/%s\t-\t-\t\theld\t2099-01-01\ta test\t%s;%s\t%s;%s\ta made-up unit of the export test\n' \
    "$mh" "$mh" "$mh2" "$me1" "$me2" >> units/status.tsv
printf '%s\n' "# test: made-up embargoed words" "$me1" "$me2" >> site/embargo.txt
# and the made-up records' units (one per kind), with the ledger's map of them (lab/tools/ledgerfiles.py)
printf 'test/crc-test\tcrc\t-\tadapter_test\tshown\t-\t-\t-\t-\ta made-up unit of the export test\n' >> units/status.tsv
printf 'test/pools-test\tpools\t-\tadapter_test\tshown\t-\t-\t-\t-\ta made-up unit of the export test\n' >> units/status.tsv
printf 'test/timers-test\ttimers\t-\tadapter_test\tshown\t-\t-\t-\t-\ta made-up unit of the export test\n' >> units/status.tsv
printf 'test/pb-test\tprotobuf\t-\tpb_test\tshown\t-\t-\t-\t-\ta made-up unit of the export test\n' >> units/status.tsv
python3 -I lab/tools/units.py write > /dev/null || { echo "units.py write failed"; exit 2; }
python3 -I lab/tools/units.py ledger-map > /dev/null || { echo "units.py ledger-map failed"; exit 2; }
git add records/crc records/pools records/timers-isr records/timers records/protobuf records/ledger units site/held-names.txt site/embargo.txt site/data/hold.txt site/data/protobuf-held.txt && git commit -q -m "test: a made-up CRC record, pools record, timers records and Protocol Buffers record; made-up held names and embargoed words"
base=$(git rev-parse HEAD)

fails=0
# case NAME FILE EXPECT_CRC_STOPPED EXPECT_RB_STOPPED EXPECT_POOLS_STOPPED [EXPECT_POOLS_ISR_STOPPED [EXPECT_TIMERS_STOPPED
#       [EXPECT_TIMERS_COST_STOPPED [EXPECT_PROTOBUF_STOPPED]]]]
# The pools concurrency kind's test sources hold the pools kind's (POOLS_ISR_TEST_SOURCES), so its records
# (records/pools-isr, of a commit whose sources differ from HEAD's, held by the host fixes) stop wherever the
# pools records do; the sixth column is given where it differs. The timers concurrency series' records
# (records/timers-isr, the made-up one) stop only where the seventh column says so (default no); the timers
# one-context series' (records/timers) where the eighth says so (default: as the seventh, the same kind directory).
# The Protocol Buffers kind's (records/protobuf: the made-up one, and the tree's, held by the recorded host fixes) stop
# where the ninth says so (default no).
case_() {
    local name=$1 file=$2 crc=$3 rb=$4 pools=$5 isr=${6:-$5} tim=${7:-no} cost=${8:-${7:-no}} pb=${9:-no} out rc got_pb=no got_crc=no got_rb=no got_pools=no got_isr=no got_tim=no got_cost=no
    git reset -q --hard "$base"
    if [ -n "$file" ]; then
        # FILE, or "CMD:<command>" (bash -c; it adds a new file itself): a line appended to FILE is the change. A
        # line appended to a list file of lab/tools/append-safe.txt is carried forward (B2), so a case that wants
        # such a file's change to stop the kind puts the line in instead (CMD:sed -i '1a ...')
        case "$file" in
            CMD:*) bash -c "${file#CMD:}" ;;
            *) printf '\n/* test change */\n' >> "$file" ;;
        esac
        git commit -q -am "test: $name"
    fi
    out=$(pe_check); rc=$?
    grep -q "under records/crc/ name commit" <<<"$out" && got_crc=yes
    grep -q "whose test sources (firmware" <<<"$out" && got_rb=yes
    grep -q "under records/pools/ name commit" <<<"$out" && got_pools=yes
    grep -q "under records/pools-isr/ name commit" <<<"$out" && got_isr=yes
    grep -q "under records/timers-isr/ name commit" <<<"$out" && got_tim=yes
    grep -q "under records/timers/ name commit" <<<"$out" && got_cost=yes
    grep -q "under records/protobuf/ name commit" <<<"$out" && got_pb=yes
    # without records of that kind in the tree, none can stop
    [ -n "$(git ls-files records/pools-isr | head -1)" ] || isr=no
    local want_rc=0
    { [ "$crc" = yes ] || [ "$rb" = yes ] || [ "$pools" = yes ] || [ "$isr" = yes ] || [ "$tim" = yes ] || [ "$cost" = yes ] || [ "$pb" = yes ]; } && want_rc=1
    if [ "$got_crc" = "$crc" ] && [ "$got_rb" = "$rb" ] && [ "$got_pools" = "$pools" ] && [ "$got_isr" = "$isr" ] && [ "$got_tim" = "$tim" ] && [ "$got_cost" = "$cost" ] && [ "$got_pb" = "$pb" ] && [ "$rc" = "$want_rc" ]; then
        echo "ok   $name: CRC records stopped: $got_crc, ring-buffer records stopped: $got_rb, pools records stopped: $got_pools, pools concurrency records stopped: $got_isr, timers records stopped: $got_tim, timers cost records stopped: $got_cost, protobuf records stopped: $got_pb"
    else
        echo "FAIL $name: CRC records stopped: $got_crc (want $crc), ring-buffer records stopped: $got_rb (want $rb), pools records stopped: $got_pools (want $pools), pools concurrency records stopped: $got_isr (want $isr), timers records stopped: $got_tim (want $tim), timers cost records stopped: $got_cost (want $cost), protobuf records stopped: $got_pb (want $pb), rc $rc"
        sed 's/^/     /' <<<"$out"
        fails=$((fails + 1))
    fi
}
# The full run's rebuilds take their libraries from a local mirror only (see the head of this file): it is filled
# and checked before the first case (before the ledger cases until 2026-12-05; the parallel units need it first)
if [ "$QUICK" != 1 ]; then
    MIRROR=${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}
    python3 -I lab/tools/lib-mirror.py fill "$MIRROR" > "$T/mirror.log" 2>&1 ||
        { echo "FAIL could not fetch the libraries into the mirror $MIRROR (no case run):"; grep -v ': in the mirror$' "$T/mirror.log" | sed 's/^/     /'; exit 1; }
    # the mirror as the rebuilds use it, bounded (lab/tools/test-lib-mirror.sh): every pin from it, no fetch nested
    # in another (2026-11-27: lazy fetches nested some 520 deep from the mirror and the host ran out of memory)
    TMPDIR=$T bash lab/tools/test-lib-mirror.sh "$MIRROR" > "$T/mirror-test.log" 2>&1 ||
        { echo "FAIL the library mirror is not safe to use (lab/tools/test-lib-mirror.sh; no case run):"; sed 's/^/     /' "$T/mirror-test.log"; exit 1; }
    eval "$(python3 -I lab/tools/lib-mirror.py env "$MIRROR")"
fi
# the ledger cases' cache (below), named here for the end's count
if [ "$FAST" = 1 ]; then LCACHE=${VL_TEST_LEDGER_CACHE:-$HOME/vl-scratch/ledger-cache}; else LCACHE=$T/ledger-cache; fi

# Parallel units (step 3 of the fast check; the owner, 2026-12-05). EXPORT_TEST_JOBS=N (default 1): the cases from
# here on run as units, the parts between the lines "#@unit NAME", N at a time. Each unit runs in a clone of its own
# of the clone made above, at the same commit (so each case sees the same commits as in one run), with the variables
# and functions made above and a directory of its own as T (its export cache, its ledger cache in the slow run, its
# outputs). Their output is printed unit by unit in their order, as one run prints it; the end (after "#@end") counts
# the cases of them all. EXPORT_TEST_JOBS=1: the units run here one after another, as they always did (the "#@"
# lines are comments).
JOBS=${EXPORT_TEST_JOBS:-1}
if [ "$JOBS" -gt 1 ]; then
    U=$T/units; mkdir -p "$U"
    { declare -p $(comm -13 <(sort <<<"$_vars0") <(compgen -v | sort) |
                   grep -vxE '_vars0|BASH[A-Z_]*|FUNCNAME|PIPESTATUS|LINENO|RANDOM|SRANDOM|SECONDS|EPOCH[A-Z]*|_|OLDPWD|PWD|COLUMNS|LINES|HISTCMD|COMP_[A-Z]*')
      declare -f; } > "$U/env.sh"
    n_units=$(python3 -I - "$SELF" "$U" <<'UNITS'
import sys
src, u = sys.argv[1:3]
lines = open(src).read().split("\n")
starts = [i for i, l in enumerate(lines) if l.startswith("#@unit ")]
end = [i for i, l in enumerate(lines) if l == "#@end"]
if len(end) != 1 or not starts or starts[-1] > end[0]:
    sys.exit("the units: no '#@end' after the '#@unit' lines")
bounds = starts + end
for k in range(len(starts)):
    with open(f"{u}/u{k:03d}.body", "w") as fh:
        fh.write("\n".join(lines[bounds[k]:bounds[k + 1]]) + "\n")
with open(f"{u}/end.body", "w") as fh:
    fh.write("\n".join(lines[end[0]:]) + "\n")
print(len(starts))
UNITS
) || exit 2
    run_unit() {   # K: the unit in a clone and a directory of its own; its output in $U/uK.out, then its rc in $U/uK.rc
        local k=$1 tu=$U/u$1
        mkdir -p "$tu"
        # (--no-checkout and the advice off: a clone of a detached HEAD prints git's advice on it even with -q)
        if git -c advice.detachedHead=false clone -q --local --no-checkout "$T/r" "$tu/r" && git -C "$tu/r" checkout -q "$base" &&
           git -C "$tu/r" config user.name test && git -C "$tu/r" config user.email test@invalid; then
            { echo 'set -uo pipefail'; echo 'export LC_ALL=C'; echo "source '$U/env.sh'"
              echo "T='$tu'; cd \"\$T/r\" || exit 2"
              echo '[ "$FAST" = 1 ] && export VL_EXPORT_CACHE=$T/export-cache'
              echo 'fails=0'; cat "$U/u$k.body"; echo 'echo "$fails" > "$T/fails"'; } > "$U/u$k.sh"
            local t0; t0=$(date +%s)
            bash "$U/u$k.sh" > "$U/u$k.out" 2>&1; echo "$?" > "$U/u$k.rc.tmp"
            # EXPORT_TEST_UNIT_TIMES=FILE: each unit's start, end and name appended (for measuring; the output is unchanged)
            [ -n "${EXPORT_TEST_UNIT_TIMES:-}" ] && printf '%s\t%s\t%s\n' "$t0" "$(date +%s)" "$(sed -n '1s/^#@unit //p' "$U/u$k.body")" >> "$EXPORT_TEST_UNIT_TIMES"
        else
            echo "FAIL unit $k: its clone could not be made" > "$U/u$k.out"; echo 2 > "$U/u$k.rc.tmp"
        fi
        rm -rf "${tu:?}/r"   # the clone; the unit's other files stay for the end
        mv "$U/u$k.rc.tmp" "$U/u$k.rc"
    }
    ( for k in $(seq -f %03g 0 $((n_units - 1))); do
          while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done
          run_unit "$k" &
      done; wait ) &
    fails=0
    for k in $(seq -f %03g 0 $((n_units - 1))); do
        while [ ! -f "$U/u$k.rc" ]; do sleep 2; done
        cat "$U/u$k.out"
        if [ -f "$U/u$k/fails" ]; then
            fails=$((fails + $(cat "$U/u$k/fails")))
        else
            echo "FAIL unit $(sed -n '1s/^#@unit //p' "$U/u$k.body"): ended (rc $(cat "$U/u$k.rc")) before its count"
            fails=$((fails + 1))
        fi
    done
    wait
    # what the end reads: the units' counts, proofs and cache logs together
    cat "$U"/u*/led-counts > "$T/led-counts" 2>/dev/null
    cat "$U"/u*/proof-n > "$T/proof-n" 2>/dev/null
    cat "$U"/u*/proof-diff > "$T/proof-diff" 2>/dev/null
    if [ "$FAST" = 1 ]; then mkdir -p "$T/export-cache"; cat "$U"/u*/export-cache/runs.log > "$T/export-cache/runs.log" 2>/dev/null; fi
    source "$U/end.body"
    exit $?
fi
#@unit cases: ring buffers and CRC
case_ "nothing changed"                                ""                                          no  no  no
case_ "a file of the CRC kind (kinds/crc/ref_crc.c)"   kinds/crc/ref_crc.c                         yes no  no
case_ "a proof of the CRC kind (kinds/crc/proof/)"     "$(git ls-files kinds/crc/proof | grep -m1 '\.c$')" no no no
case_ "a ring-buffer file (firmware/, not common)"     firmware/nrf5340-rb-bench/main.c            no  yes no
case_ "the DMA test's decoder (rb-dma-stress/decode.py)" firmware/rb-dma-stress/decode.py         no  yes no
case_ "the board support (firmware/common)"            firmware/common/benchboot.c                 yes yes yes yes yes yes yes
case_ "a version 2 program the kinds import"           firmware/nrf5340-rb-bench/onebundle.py      yes yes yes yes yes yes yes
#@unit cases: pools
case_ "pools: the reference (kinds/pools/adapter_ref.c)" kinds/pools/adapter_ref.c                 no  no  yes
case_ "pools: the bench program (bench/main.c)"        kinds/pools/bench/main.c                    no  no  yes
case_ "pools: the runner (bench/run-pools.py)"         kinds/pools/bench/run-pools.py              no  no  yes yes yes yes yes
case_ "pools: the slots (slots.txt, a line put in)"     "CMD:sed -i '1a /* test change */' kinds/pools/slots.txt" no  no  yes
case_ "pools: the host test (test_pool.c)"             kinds/pools/test_pool.c                     no  no  no
case_ "pools: a proof (kinds/pools/proof/)"            "$(git ls-files kinds/pools/proof | grep -m1 '\.c$')" no no no
case_ "pools: a host-only shim (shims/host/)"          kinds/pools/shims/host/ARMCM_host.h         no  no  no
case_ "pools: the host Makefile"                       kinds/pools/Makefile                        no  no  no
case_ "pools: the record path's test"                  kinds/pools/bench/test_poolrecords.py       no  no  no
case_ "pools: the claims file (claims.tsv)"            kinds/pools/claims.tsv                      no  no  no
case_ "pools: the repeat script (repeat.sh)"           kinds/pools/repeat.sh                       no  no  no
case_ "pools: the comparison (bench/poolscompare.py)"  kinds/pools/bench/poolscompare.py           no  no  no
case_ "pools: control, an adapter (adapter_lwip.c)"    kinds/pools/adapter_lwip.c                  no  no  yes
case_ "pools concurrency: its image (pools-isr/main.c)" kinds/pools-isr/main.c                     no  no  no  yes
case_ "pools concurrency: its host check (contract.c)"  kinds/pools-isr/contract.c                  no  no  no
case_ "pools concurrency: the runner timers import (run-isr.py)" kinds/pools-isr/run-isr.py         no  no  no  yes yes no
#@unit cases: timers
case_ "timers: an adapter (kinds/timers/adapter_ref.c)" kinds/timers/adapter_ref.c                 no  no  no  no  yes
case_ "timers: the harness (bench/main.c)"             kinds/timers/bench/main.c                   no  no  no  no  yes
case_ "timers: the classes built in (contract.c)"      kinds/timers/contract.c                     no  no  no  no  yes
case_ "timers: the Rust library (rust/src/lib.rs)"     kinds/timers/rust/src/lib.rs                no  no  no  no  yes
case_ "timers: the runner (bench/run-timers.py)"       kinds/timers/bench/run-timers.py            no  no  no  no  yes
case_ "timers: the pins (libs.lock, a line put in)"     "CMD:sed -i '1a /* test change */' kinds/timers/libs.lock" no  no  no  no  yes
case_ "timers: the host test (test_timers.c)"          kinds/timers/test_timers.c                  no  no  no  no  no
case_ "timers: the claims file (claims.tsv)"           kinds/timers/claims.tsv                     no  no  no  no  no
case_ "timers: the job script (bench/enqueue.sh)"      kinds/timers/bench/enqueue.sh               no  no  no  no  no
case_ "timers: the repeat from outside (repeat.sh)"     kinds/timers/repeat.sh                      no  no  no  no  no
case_ "timers: its compare step (timerscompare.py)"    kinds/timers/bench/timerscompare.py         no  no  no  no  no
case_ "timers cost: its image (bench/onemain.c)"       kinds/timers/bench/onemain.c                no  no  no  no  no  yes
case_ "timers cost: the runner (bench/run-cost.py)"    kinds/timers/bench/run-cost.py              no  no  no  no  no  yes
case_ "timers cost: the slots (slots.txt, a line put in)" "CMD:sed -i '1a /* test change */' kinds/timers/slots.txt" no  no  no  no  no  yes
case_ "timers cost: what is counted apart (apart.txt)" kinds/timers/bench/apart.txt                no  no  no  no  no  yes
case_ "timers cost: its no-board test"                 kinds/timers/bench/test_costrunner.py       no  no  no  no  no  no
case_ "timers cost: its job script (enqueue-cost.sh)"  kinds/timers/bench/enqueue-cost.sh          no  no  no  no  no  no
#@unit cases: protobuf
case_ "protobuf: an adapter (adapter_nanopb.c)"        kinds/protobuf/adapter_nanopb.c             no  no  no  no  no  no  yes
case_ "protobuf: the harness (bench/pbmain.c)"         kinds/protobuf/bench/pbmain.c               no  no  no  no  no  no  yes
case_ "protobuf: the runner (bench/run-pb.py)"         kinds/protobuf/bench/run-pb.py              no  no  no  no  no  no  yes
case_ "protobuf: the record writer (bench/pbrecords.py)" kinds/protobuf/bench/pbrecords.py         no  no  no  no  no  no  yes
case_ "protobuf: the slots (slots.txt, a line put in)"  "CMD:sed -i '1a /* test change */' kinds/protobuf/slots.txt" no  no  no  no  no  no  yes
case_ "protobuf: the pins (libs.lock, a line put in)"  "CMD:sed -i '1a /* test change */' kinds/protobuf/libs.lock" no  no  no  no  no  no  yes
case_ "protobuf: a generator's script (gen/run_nanopb.py)" kinds/protobuf/gen/run_nanopb.py        no  no  no  no  no  no  yes
case_ "protobuf: the Rust crates (rust/Cargo.toml)"    kinds/protobuf/rust/Cargo.toml              no  no  no  no  no  no  yes
case_ "protobuf: step A's host test (host/harness.c)"  kinds/protobuf/host/harness.c               no  no  no  no  no  no  no
case_ "protobuf: the host run of the harness (bench/hostrun.py)" kinds/protobuf/bench/hostrun.py   no  no  no  no  no  no  no
case_ "protobuf: the claims file (claims.tsv)"         kinds/protobuf/claims.tsv                   no  no  no  no  no  no  no
case_ "protobuf: its job script (bench/enqueue-pb.sh)" kinds/protobuf/bench/enqueue-pb.sh          no  no  no  no  no  no  no
case_ "protobuf: its no-board test (test_pbrunner.py)" kinds/protobuf/bench/test_pbrunner.py       no  no  no  no  no  no  no
case_ "protobuf: a held configuration's file (held/)"   "$(git ls-files kinds/protobuf/held | grep -m1 '\.cpp$')" no no no no no no yes
case_ "protobuf: the board class it imports (pools' onepool.py)" kinds/pools/bench/onepool.py      no  no  yes yes yes yes yes

#@unit carry-forward
# Carry-forward ((B2); the reviewer's ruling, 2026-12-06; public-export.py carried()): a ledger file made at an
# earlier commit holds when every test source since then is the same, a new file, or a list file of
# lab/tools/append-safe.txt with lines appended, each a comment or with a key (its first field) the old text has not.
# An append to a compiled source voids it (the cases above: ref_crc.c, adapter_ref.c, ...), and so does a list file
# with a line changed, removed, or a key appended again, or a ledger whose head names a commit it was not made at.
ckey=$(grep -v '^#' kinds/crc/configs.txt | awk 'NF {print $1; exit}')
case_ "carry: a line with a new key appended to kinds/crc/configs.txt" \
    "CMD:printf 'adapter_vlcarry   c   a made-up configuration\n' >> kinds/crc/configs.txt" no no no
case_ "carry: a comment appended to kinds/pools/slots.txt" "CMD:printf '# a test comment\n' >> kinds/pools/slots.txt" no no no
case_ "carry: lines with new keys appended to version 2's configs.txt and slots.txt" \
    "CMD:printf 'adapter_vlcarry   c   a made-up configuration\n' >> firmware/nrf5340-rb-bench/configs.txt && printf 'adapter_vlcarry 0 99 4096 4096\n' >> firmware/nrf5340-rb-bench/slots.txt" \
    no no no
case_ "carry: a new file (kinds/crc/adapter_vlcarry.c)" \
    "CMD:printf '/* a made-up adapter */\n' > kinds/crc/adapter_vlcarry.c && git add kinds/crc/adapter_vlcarry.c" no no no
case_ "carry: an append to a compiled source voids (kinds/crc/ref_crc.c)" kinds/crc/ref_crc.c yes no no
case_ "carry: a line of a list file changed voids (kinds/crc/configs.txt)" \
    "CMD:sed -i '0,/^$ckey /s//$ckey  /' kinds/crc/configs.txt" yes no no
case_ "carry: a line of a list file removed voids (kinds/crc/configs.txt)" \
    "CMD:sed -i '0,/^$ckey /{/^$ckey /d}' kinds/crc/configs.txt" yes no no
case_ "carry: a key appended again voids (kinds/crc/configs.txt)" \
    "CMD:printf '$ckey   c   the same key again\n' >> kinds/crc/configs.txt" yes no no
case_ "carry: an append to a Makefile voids (version 2's Makefile)" firmware/nrf5340-rb-bench/Makefile no yes no
case_ "carry: a ledger head naming a commit it was not made at voids" \
    "CMD:for f in \$(git ls-files records/ledger/crc); do jq '.commit = \"0000000000000000000000000000000000000000\"' \$f > \$f.n && mv \$f.n \$f; done && printf 'adapter_vlcarry   c   a made-up configuration\n' >> kinds/crc/configs.txt" \
    yes no no
# the host side of a stress record ((B2), the reviewer's ruling (c), 2026-12-06: public-export.py same_host_side()): a
# made-up stress record of the commit before (no image checksum, so it stops either way) is held to its host side
# after a change that neither carries nor counts as a host fix (an append to version 2's Makefile): a new key appended
# to version 2's configs.txt leaves its host side standing (it stops for its missing checksum), a line put in does not
# (it stops for its scripts and judges)
for how in appended put; do
    git reset -q --hard "$base"; p0=$(git rev-parse HEAD)
    mkdir -p records/stress
    printf '{"source_commit": "%s", "board": "test", "libs": []}\n' "${p0:0:12}" > records/stress/test-rb-stress-single-0.json
    git add records/stress && git commit -q -m "test: a made-up stress record of the commit before"
    printf '\n/* test change */\n' >> firmware/nrf5340-rb-bench/Makefile
    if [ "$how" = appended ]; then
        printf 'adapter_vlcarry   c   a made-up configuration\n' >> firmware/nrf5340-rb-bench/configs.txt; want="has no image checksum"
    else
        sed -i '1a # a test line put in' firmware/nrf5340-rb-bench/configs.txt; want="the scripts and judges"
    fi
    git commit -q -am "test: version 2's Makefile changed, a line $how in its configs.txt"
    out=$(pe_check); rc=$?
    why=$(awk -v c="name commit ${p0:0:12}," 'f {print; exit} index($0, c) {f = 1}' <<<"$out")
    if [ "$rc" = 1 ] && grep -q "test-rb-stress-single-0.json" <<<"$why" && grep -q "$want" <<<"$why"; then
        echo "ok   carry: a stress record's host side, a line $how in version 2's configs.txt: '$want'"
    else
        echo "FAIL carry: a stress record's host side, a line $how in version 2's configs.txt: rc $rc, want '$want':"
        sed 's/^/     /' <<<"${why:-$out}" | cut -c1-300 | head -n 8; fails=$((fails + 1))
    fi
done
# a campaign summary (records/campaign: no image field at all; the reviewer's ruling (A), 2026-12-06) of the commit
# before, after a change that voids the host fixes and the carry (an append to version 2's Makefile): it stands only
# when its commit has a record with an image checksum and every such record stands on a matching ledger entry (a ledger
# file made here by hand: one entry, its head the sources of HEAD). Stops: the checksum record's entry differs; the
# commit has no checksum record; a record of the summary's shape but with an image field (not a summary). The
# checksum record "not checked": for a library fetch that failed, the summary stops with "could not fetch the
# libraries"; for another failure (a build that failed), with the reason of "differs"
hsrc() { python3 -I -c "import importlib.util; s = importlib.util.spec_from_file_location('pe', 'lab/tools/public-export.py')
pe = importlib.util.module_from_spec(s); s.loader.exec_module(pe); print(pe.source_ids('HEAD')[0])"; }
sha_a=$(printf a%.0s {1..64}); sha_b=$(printf b%.0s {1..64})
for how in stands differs no-checksum-record not-a-summary fetch-failed build-failed; do
    git reset -q --hard "$base"; p0=$(git rev-parse HEAD)
    mkdir -p records/stress records/campaign/test
    [ "$how" = no-checksum-record ] ||
        printf '{"source_commit": "%s", "board": "test", "libs": [], "fw_sha256": "%s"}\n' "${p0:0:12}" "$sha_a" \
            > records/stress/test-rb-stress-single-1.json
    extra=; [ "$how" = not-a-summary ] && extra=', "image_sha256": "'$sha_a'"'
    printf '{"board": "test", "campaigns": ["test"], "commits": ["%s"], "modes": {}%s}\n' "${p0:0:12}" "$extra" \
        > records/campaign/test/test-board.json
    git add records && git commit -q -m "test: a made-up campaign summary ($how)"
    printf '\n/* test change */\n' >> firmware/nrf5340-rb-bench/Makefile
    git commit -q -am "test: version 2's Makefile changed"
    lf=$(git ls-files 'records/ledger/bench-v2/*.json' | head -n 1)
    esha=$sha_a; [ "$how" = differs ] && esha=$sha_b
    entry='{"fw_sha256": $s, "result": "match"}'
    case $how in
        fetch-failed) entry='{"fw_sha256": $s, "result": "not checked", "note": "could not fetch the libraries: build failed (run.sh exit 128), log: <tmp>/verify.log: fatal: transport '"'https'"' not allowed"}' ;;
        build-failed) entry='{"fw_sha256": $s, "result": "not checked", "note": "build failed (run.sh exit 2), log: <tmp>/verify.log: make: *** [all] Error 1"}' ;;
    esac
    jq --arg s "$esha" --arg src "$(hsrc)" '.sources = $src | .records["test-rb-stress-single-1.json"] = '"$entry" \
        "$lf" > "$lf.n" && mv "$lf.n" "$lf"
    git commit -q -am "test: a ledger entry for the made-up record"
    out=$(pe_check); rc=$?
    why=$(awk -v c="name commit ${p0:0:12}," 'index($0, c) {f = 1; next} /RECORDS:/ {f = 0} f' <<<"$out")
    case $how in
        stands) ok=$(! grep -q "test-board.json" <<<"$why" && grep -q ", 1 campaign summaries of such commits" <<<"$out" && echo y) ;;
        differs) ok=$(grep -q "test-board.json" <<<"$why" && grep -q "do not all stand on the rebuild ledger" <<<"$why" && echo y) ;;
        fetch-failed) ok=$(grep "test-board.json" <<<"$why" | grep -q "could not fetch the libraries, so a campaign summary" && echo y) ;;
        build-failed) ok=$(grep "test-board.json" <<<"$why" | grep -q "do not all stand on the rebuild ledger" && echo y) ;;
        no-checksum-record) ok=$(grep -q "test-board.json" <<<"$why" && grep -q "none of whose records holds an image checksum" <<<"$why" && echo y) ;;
        not-a-summary) ok=$(grep -q "test-board.json" <<<"$why" && grep -q "it has no image checksum, so it is made again" <<<"$why" && echo y) ;;
    esac
    if [ "$ok" = y ] && [ "$rc" = 1 ]; then
        echo "ok   carry: a campaign summary of the commit before, $how"
    else
        echo "FAIL carry: a campaign summary of the commit before, $how: rc $rc:"
        sed 's/^/     /' <<<"${why:-$out}" | cut -c1-300 | head -n 8; grep -o ', [0-9]* campaign summaries[^,]*' <<<"$out"; fails=$((fails + 1))
    fi
done

#@unit licence
# the GPL-3.0-only files (public-export.py GPL_HEADERS, read from the held configurations' list at HEAD): a file that
# includes such a header without the SPDX line, or a file with the line that kinds/protobuf/LICENSE-NOTES.md does not
# name, stops the export, which names the file; the same in a path left out (the held directory, lab/drafts) does not.
# The header names are read from the list, so this file names none.
# (a header whose own name holds a held name would stop the export by the held-name check first: one that holds none)
gh=$(grep -v '^#' kinds/protobuf/held/gpl-headers.txt | awk '$1 == "*" {print $2}' |
     grep -viE -f <(grep -v '^#' site/held-names.txt | sed '/^$/d') | head -n 1)
gk=$(grep -v '^#' kinds/protobuf/held/gpl-headers.txt | awk '$1 == "kinds/protobuf/" {print $2; exit}')
lcase() {   # NAME FILE WANT_STOPPED EDIT (sed script, or "+TEXT" to append a line)
    local name=$1 file=$2 want=$3 edit=$4 out rc got=no
    git reset -q --hard "$base"
    mkdir -p "$(dirname "$file")"
    case $edit in +*) printf '%s\n' "${edit:1}" >> "$file" ;; *) sed -i "$edit" "$file" ;; esac
    git add "$file"; git commit -q -m "test: $name"
    out=$(pe_check); rc=$?
    grep -q "LICENCE: $file:" <<<"$out" && got=yes
    if [ "$got" = "$want" ] && { [ "$want" = no ] || [ "$rc" = 1 ]; }; then
        echo "ok   $name: stopped: $got"
    else
        echo "FAIL $name: stopped: $got (want $want), rc $rc"; grep -E "LICENCE|licence" <<<"$out" | sed 's/^/     /'; fails=$((fails + 1))
    fi
}
lcase "licence: a file with the GPL line that LICENSE-NOTES.md does not name" kinds/protobuf/adapter_nanopb.c yes \
    '1i // SPDX-License-Identifier: GPL-3.0-only'
lcase "licence: a GPL header included without the line (ref_codec.c)" kinds/protobuf/ref_codec.c yes "+#include \"$gh\""
lcase "licence: a generated GPL header included without the line (bench/pbmain.c)" kinds/protobuf/bench/pbmain.c yes \
    "+#include \"$gk\""
lcase "licence: the same in the held directory (left out)" kinds/protobuf/held/test-include.cpp no "+#include \"$gh\""
lcase "licence: the same in a path left out (lab/drafts)" lab/drafts/test-include.cpp no "+#include \"$gh\""

#@unit host fixes: the DMA test
# a recorded host fix taken away: without the DMA test's entries in records/host-fixes.json (no test source changes,
# so the ledger still holds) the ring-buffer records of the commits before that change stop; with them nothing stops
# ("nothing changed" above)
git reset -q --hard "$base"
python3 -I - <<'PY'
import json
p = "records/host-fixes.json"
d = json.load(open(p))
d["fixes"] = [e for e in d["fixes"] if not e["file"].startswith("firmware/rb-dma-stress/")]
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
PY
git commit -q -am "test: the DMA test's host fixes taken away"
out=$(pe_check); rc=$?
if [ "$rc" = 1 ] && grep -q "whose test sources (firmware" <<<"$out" && grep -q "the scripts and judges at that commit are not those of HEAD" <<<"$out"; then
    echo "ok   the DMA test's host fixes taken away: ring-buffer records stopped: yes"
else
    echo "FAIL the DMA test's host fixes taken away: ring-buffer records stopped: no (want yes), rc $rc"; sed 's/^/     /' <<<"$out"; fails=$((fails + 1))
fi

#@unit host fixes: a judge file
# a recorded host fix of a judge file (PROTOBUF_HOST_FIXABLE's expected-sets.json) may move verdicts between files, and
# change them only for one configuration's own, at its library's new pin (the reviewer's ruling, 2026-12-03). For each
# such entry whose two blobs both hold a configuration with other verdicts: that is one configuration, and
# lab/tools/json-same-but.py, given its differing keys, finds the blobs equal apart from those (exit 0) and refuses when
# told a key of another configuration instead (exit 1). An entry that adds the file or only moves verdicts is not judged
git reset -q --hard "$base"
jsb=$(python3 -I - <<'PY'
import json, subprocess
def blob(x):
    return json.loads(subprocess.run(["git", "show", x], capture_output=True, check=True, text=True).stdout)
def leaves(d, pre=""):
    if isinstance(d, dict):
        out = {}
        for k, v in d.items():
            out.update(leaves(v, f"{pre}{k}/"))
        return out
    return {pre.rstrip("/"): d}
for e in json.load(open("records/host-fixes.json"))["fixes"]:
    if not e["file"].endswith("/expected-sets.json") or e["from"] == "none":
        continue
    a, b = blob(e["from"]), blob(e["to"])
    both = sorted(set(a.get("configs", {})) & set(b.get("configs", {})))
    changed = [c for c in both if a["configs"][c] != b["configs"][c]]
    if not changed:
        continue                      # moved between files only
    la, lb = leaves(a), leaves(b)
    keys = sorted(k for k in set(la) | set(lb) if la.get(k) != lb.get(k))
    other = next((k for k in sorted(la) for c in both if c not in changed and k.startswith(f"configs/{c}/")), "")
    print(e["from"], e["to"], len(changed), other, *keys, sep="\t")
PY
)
n=0; bad=0
while IFS=$'\t' read -r from to nconf other keys; do
    [ -n "$from" ] || continue
    n=$((n + 1))
    if [ "$nconf" != 1 ] || [ -z "$other" ] || ! python3 -I lab/tools/json-same-but.py "$from" "$to" $keys >/dev/null \
        || python3 -I lab/tools/json-same-but.py "$from" "$to" "$other" >/dev/null 2>&1; then
        bad=$((bad + 1))
    fi
done <<<"$jsb"
if [ "$n" -ge 1 ] && [ "$bad" = 0 ]; then
    echo "ok   the host fixes that change a judge file's verdicts (expected-sets.json): $n, each one configuration's own (json-same-but.py)"
else
    echo "FAIL the host fixes that change a judge file's verdicts (expected-sets.json): $n, $bad not one configuration's own"; fails=$((fails + 1))
fi

#@unit host fixes: benchmark records only
# a fix that counts towards benchmark records only (BENCH_ONLY_FIXABLE, DECISIONS 2026-12-01) never holds a stress
# record: summarize.py changed with a recorded host fix, and a made-up stress record of the commit before the change.
# The stress record stops as one whose scripts and judges are not HEAD's; the benchmark records' host side stands
# through the same fix (they stop only for want of a ledger of the new sources, which the change makes old)
git reset -q --hard "$base"
p0=$(git rev-parse HEAD)
f=firmware/nrf5340-rb-stress/summarize.py
from=$(git rev-parse "HEAD:$f"); printf '\n# test change\n' >> "$f"; to=$(git hash-object "$f")
python3 -I - "$f" "$from" "$to" <<'PY2'
import json, sys
p = "records/host-fixes.json"
d = json.load(open(p))
d["fixes"].append({"file": sys.argv[1], "from": sys.argv[2], "to": sys.argv[3], "date": "2026-12-01", "what": "test",
                   "numbers": "test", "control": "test"})
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
PY2
git commit -q -am "test: summarize.py changed, with a recorded host fix"
mkdir -p records/stress
printf '{"source_commit": "%s", "board": "test", "libs": []}\n' "${p0:0:12}" > records/stress/test-rb-stress-single-0.json
git add records/stress && git commit -q -m "test: a made-up stress record of the commit before"
out=$(pe_check); rc=$?
held=$(grep -E '^ +[0-9]+: the scripts and judges' <<<"$out" || true)
if [ "$rc" = 1 ] && grep -q "test-rb-stress-single-0.json" <<<"$held" && ! grep -q "bench-v2/" <<<"$held"; then
    echo "ok   a stress record of an earlier commit, summarize.py fixed: the stress record stopped, the benchmark records' host side stands"
else
    echo "FAIL a stress record of an earlier commit, summarize.py fixed: rc $rc"; sed 's/^/     /' <<<"$out" | cut -c1-300; fails=$((fails + 1))
fi

#@unit two-core copies
# the two-core copies (XCORE_HOST, the reviewer's ruling 2026-12-03): a made-up record of a two-core run (per_lib.xcore)
# of the commit before stands while the copies are the same; after a change to a copy (run_xcore.sh) it stops as one
# whose two-core copies are not HEAD's, and no other record stops for that change
git reset -q --hard "$base"
p0=$(git rev-parse HEAD)
mkdir -p records/stress
printf '{"source_commit": "%s", "board": "test", "libs": [], "per_lib": {"one_library_per_reset": true, "xcore": true}}\n' "${p0:0:12}" \
    > records/stress/test-rb-stress-smp-0.json
git add records/stress && git commit -q -m "test: a made-up two-core record of the commit before"
out1=$(pe_check); rc1=$?
printf '\n# test change\n' >> firmware/nrf5340-rb-stress/run_xcore.sh
git commit -q -am "test: a two-core copy changed"
out=$(pe_check); rc=$?
xs=$(grep -E '^ +[0-9]+: the two-core copies' <<<"$out" || true)
if [ "$rc1" = 0 ] && [ "$rc" = 1 ] && grep -q "test-rb-stress-smp-0.json" <<<"$xs" && grep -q "^ *1: the two-core copies" <<<"$xs" \
    && ! grep -qE '^ +[0-9]+: the scripts and judges' <<<"$out"; then
    echo "ok   a two-core copy changed: the two-core record of the commit before stopped, no other record"
else
    echo "FAIL a two-core copy changed: rc before $rc1, after $rc"; sed 's/^/     /' <<<"$out" | cut -c1-300; fails=$((fails + 1))
fi

#@unit archive
# an archived series whose records have left the tree (method version 3: replaced at their paths by the
# records measured again) is kept in the public history its entry names: nothing stops; a series only partly
# gone still stops the export (the records are not the ones archived)
acase() {   # NAME WANT_STOPPED PATH...
    local name=$1 want=$2 out rc got=no; shift 2
    git reset -q --hard "$base"; git rm -q -r "$@"; git commit -q -m "test: $name"
    out=$(pe_check); rc=$?
    grep -q "the records are not the ones archived" <<<"$out" && got=yes
    local want_rc=0
    [ "$want" = yes ] && want_rc=1
    if [ "$got" = "$want" ] && [ "$rc" = "$want_rc" ]; then
        echo "ok   $name: stopped: $got"
    else
        echo "FAIL $name: stopped: $got (want $want), rc $rc"; sed 's/^/     /' <<<"$out"; fails=$((fails + 1))
    fi
}
# (version 1's series: its 215 records are still in the tree, under records/bench, stress and campaign; the
# series "before method version 3" left it when the records measured again replaced them). The lists are read at
# $base: read at the commit the case before left (until 2026-12-05), they held that case's made-up record
# records/stress/test-rb-stress-smp-0.json, the first case's git rm stopped on it (it is not at $base) and that case
# removed nothing (its unit run alone, EXPORT_TEST_JOBS=4, showed it)
git reset -q --hard "$base"
one_archived=$(git ls-files records/bench | grep -m1 '\.json$')
# version 1's records: records/bench and the files directly in records/stress and records/campaign (a later
# campaign's records are in subdirectories, collect_records.py --sub, 2026-12-02: they stay)
v1_records=$(git ls-files records/bench; git ls-files records/stress records/campaign | awk -F/ 'NF == 3')
acase "archive: version 1's records all left the tree" no $v1_records
acase "archive: only version 1's stress records left (a series partly gone)" yes records/stress
acase "archive: one record of version 1 left the tree" yes "$one_archived"

#@unit session names
# session names (site/session-names.txt): one put into a public file stops the export, which names the file
# and the line; the same in a path left out (lab/drafts) does not
scase() {   # NAME FILE WANT_STOPPED
    local name=$1 file=$2 want=$3 out rc got=no want_rc=0
    git reset -q --hard "$base"
    printf '\nwritten by %s\n' "$(grep -v '^#' site/session-names.txt | sed -n 1p)" >> "$file"
    git commit -q -am "test: $name"
    out=$(pe_check); rc=$?
    grep -q "SESSION NAME: $file:$(wc -l < "$file"):" <<<"$out" && got=yes
    [ "$want" = yes ] && want_rc=1
    if [ "$got" = "$want" ] && [ "$rc" = "$want_rc" ] && grep -q "$([ "$want" = yes ] && echo 1 || echo 0) with session names" <<<"$out"; then
        echo "ok   $name: stopped: $got"
    else
        echo "FAIL $name: stopped: $got (want $want), rc $rc"; sed 's/^/     /' <<<"$out"; fails=$((fails + 1))
    fi
}
scase "session name: in a public file (README.md)" README.md yes
scase "session name: in a path left out (lab/drafts)" "$(git ls-files lab/drafts | grep -m1 '\.md$')" no

#@unit embargoed words
# the embargoed words (site/embargo.txt, which is never exported): two made-up words the clone's list holds (above), put
# into a public file, stop the export, which names the file; the same in a path left out (lab/drafts) does not. They
# are no real embargoed words, so this file names none.
ecase() {   # NAME FILE WORD WANT_STOPPED
    local name=$1 file=$2 word=$3 want=$4 out rc got=no want_rc=0
    git reset -q --hard "$base"
    printf '\nsee %s\n' "$word" >> "$file"
    git commit -q -am "test: $name"
    out=$(pe_check); rc=$?
    grep -q "EMBARGO: $file:" <<<"$out" && got=yes
    [ "$want" = yes ] && want_rc=1
    if [ "$got" = "$want" ] && [ "$rc" = "$want_rc" ]; then
        echo "ok   $name: stopped: $got"
    else
        echo "FAIL $name: stopped: $got (want $want), rc $rc"; sed 's/^/     /' <<<"$out"; fails=$((fails + 1))
    fi
}
ew1=$me2; ew2=$me1   # the made-up words (above), the list's last two
ecase "embargo: the list's last word in a public file (README.md)" README.md "$ew1" yes
ecase "embargo: the list's word before it in a timers file (kinds/timers/README.md)" kinds/timers/README.md "$ew2" yes
ecase "embargo: the same in a path left out (lab/drafts)" "$(git ls-files lab/drafts | grep -m1 '\.md$')" "$ew1" no
# the wrap check's held path (site/embargo-paths.txt): in the tree once the wrap check's files are merged; until then
# the case is skipped, and says so
if [ -n "$(git ls-files verify/wrap/held)" ]; then
    ecase "embargo: the same in the wrap check's held path (verify/wrap/held)" "$(git ls-files verify/wrap/held | grep -m1 '\.c$')" "$ew1" no
else
    echo "skip embargo: the same in the wrap check's held path (verify/wrap/held is not in this tree)"
fi

#@unit the export: SAME_SOURCES and stubs
# the export writes the CRC records' commits to SAME_SOURCES_CRC: exactly the
# commits (12 digits, sorted) the records under records/crc of the clone name,
# the made-up record's and the tree's real ones, but those whose records the
# clone's ledger (records/ledger, entries crc/...) holds: those are not
# of the tree's test sources, the ledger stands for them
git reset -q --hard "$base"
all_same=$(find records/crc -name '*.json' -exec jq -r '.bench_commit[0:12]' {} + | sort -u)
held=$( led_json shown | jq -r '.records | keys[] | select(startswith("crc/"))' |
        while read -r k; do [ -f "records/$k" ] && jq -r '.bench_commit[0:12]' "records/$k"; done | sort -u)
want_same=$(comm -23 <(echo "$all_same") <(echo "$held") | sed '/^$/d')
if python3 lab/tools/public-export.py "$T/out" >/dev/null && [ "$(cat "$T/out/SAME_SOURCES_CRC")" = "$want_same" ]; then
    echo "ok   the export lists the CRC records' commits in SAME_SOURCES_CRC ($(echo $want_same))"
else
    echo "FAIL SAME_SOURCES_CRC is '$(echo $(cat "$T/out/SAME_SOURCES_CRC" 2>/dev/null))', want '$(echo $want_same)'"; fails=$((fails + 1))
fi
want_pools=$(find records/pools -name '*.json' -exec jq -r '.bench_commit[0:12]' {} + | sort -u)
if [ -f "$T/out/SAME_SOURCES_POOLS" ] && [ "$(cat "$T/out/SAME_SOURCES_POOLS")" = "$want_pools" ]; then
    echo "ok   the export lists the pools records' commits in SAME_SOURCES_POOLS ($(echo $want_pools))"
else
    echo "FAIL SAME_SOURCES_POOLS is '$(echo $(cat "$T/out/SAME_SOURCES_POOLS" 2>/dev/null))', want '$(echo $want_pools)'"; fails=$((fails + 1))
fi
# as for CRC: the exported records' commits (not the held ones, the host records or the ledgers) but those the ledger holds
all_pb=$(find records/protobuf -path records/protobuf/held -prune -o -path records/protobuf/host -prune -o \
         -name '*.json' ! -name rebuilt.json -print | xargs jq -r '.bench_commit[0:12]' | sort -u)
held_pb=$( led_json shown | jq -r '.records | keys[] | select(startswith("protobuf/"))' |
          while read -r k; do [ -f "records/$k" ] && jq -r '.bench_commit[0:12]' "records/$k"; done | sort -u)
want_pb=$(comm -23 <(echo "$all_pb") <(echo "$held_pb") | sed '/^$/d')
if [ -f "$T/out/SAME_SOURCES_PROTOBUF" ] && [ "$(cat "$T/out/SAME_SOURCES_PROTOBUF")" = "$want_pb" ]; then
    echo "ok   the export lists the Protocol Buffers records' commits in SAME_SOURCES_PROTOBUF ($(echo $want_pb))"
else
    echo "FAIL SAME_SOURCES_PROTOBUF is '$(echo $(cat "$T/out/SAME_SOURCES_PROTOBUF" 2>/dev/null))', want '$(echo $want_pb)'"; fails=$((fails + 1))
fi
# The internal paths (site/internal-paths.txt) and their stubs (lab/public-stubs/PATH, exported at PATH): in the
# clone's export no path is under lab/public-stubs/, every stub is at the path it stands for, byte for byte, and
# no other internal path is there
stubs=$(git ls-files lab/public-stubs | sed 's#^lab/public-stubs/##')
bad_s=""; for s in $stubs; do cmp -s "lab/public-stubs/$s" "$T/out/$s" || bad_s="$bad_s $s"; done
n_int=$(python3 -I - "$T/out" <<'EOF'
import importlib.util, os, subprocess, sys
s = importlib.util.spec_from_file_location("pe", os.path.join("lab", "tools", "public-export.py"))
pe = importlib.util.module_from_spec(s); s.loader.exec_module(pe)
lists = pe.internal_paths()
stubs = {f[len(pe.STUBS):] for f in subprocess.run(["git", "ls-files", pe.STUBS], capture_output=True, text=True).stdout.split()}
out = [os.path.relpath(os.path.join(d, f), sys.argv[1]) for d, _, fs in os.walk(sys.argv[1]) for f in fs]
print(sum(1 for f in out if (pe.is_internal(f, lists) or f.startswith(pe.STUBS)) and f not in stubs))
EOF
)
n_stubs=$(wc -w <<<"$stubs")
if [ "$n_stubs" -gt 0 ] && [ -z "$bad_s" ] && [ "$n_int" = 0 ] && [ ! -e "$T/out/lab/public-stubs" ]; then
    echo "ok   the export holds no internal path and no lab/public-stubs/; its $n_stubs stubs, each at its path, byte for byte"
else
    echo "FAIL the internal paths: $n_int exported, lab/public-stubs/ $([ -e "$T/out/lab/public-stubs" ] && echo exported || echo not exported), stubs not byte-equal:${bad_s:- none} ($n_stubs stubs)"
    fails=$((fails + 1))
fi
#@unit the site from the export
# the site built from an export of the tree at hand (as the publication builds it; the tree before the made-up
# records, which have no site data): no page, no line of reports.html, no sitemap entry and no link for a report
# on the internal list; reports.html lists each exported report once
int_reps=$(grep -v '^#' site/internal-paths.txt | grep '^reports/.*\.md$' | sed 's#^reports/##; s#\.md$##')
git checkout -q "$src"; python3 lab/tools/public-export.py "$T/out-src" > /dev/null 2>&1; git checkout -q "$base"
s_out=$(python3 "$T/out-src/site/build.py" "$T/site" 2>&1); s_rc=$?
n_pub=$(ls "$T/out-src/reports" 2>/dev/null | grep -c '\.md$')
n_list=$(grep -o '<li><a href="report-[^"]*"' "$T/site/reports.html" 2>/dev/null | wc -l)
seen=""; for r in $int_reps; do grep -rqF -- "$r" "$T/site" && seen="$seen $r"; done
if [ "$s_rc" = 0 ] && [ -n "$int_reps" ] && [ -z "$seen" ] && [ "$n_list" = "$n_pub" ] && [ ! -e "$T/site/report-$(sed -n 1p <<<"$int_reps").html" ]; then
    echo "ok   the site from the export: $(ls "$T/site"/*.html | wc -l) pages, reports.html lists the $n_pub exported reports, none of the $(wc -w <<<"$int_reps") internal ones anywhere"
else
    echo "FAIL the site from the export: build rc $s_rc, reports.html $n_list lines for $n_pub reports, internal reports seen:${seen:- none}"
    tail -n 3 <<<"$s_out" | sed 's/^/     /'; fails=$((fails + 1))
fi
# the site's own tests (site/test_*.py that take a built site, and the kinds text's cases) on that site and that
# export, as exported, and the MCP server's (its port of site/compare.js against the page under gjs, and its tools):
# they ran by hand only, and test_kind_chooser.py and the parity test stood red on main unseen (2026-12-06)
for st in test_kind_chooser.py test_lists.py test_kinds_text.py; do
    [ -f "$T/out-src/site/$st" ] || { echo "FAIL the site's own tests: site/$st is not in the export"; fails=$((fails + 1)); continue; }
    a=("$T/site"); [ "$st" = test_kinds_text.py ] && a=()
    st_out=$(cd "$T/out-src" && python3 -I "site/$st" "${a[@]}" 2>&1); st_rc=$?
    if [ "$s_rc" = 0 ] && [ "$st_rc" = 0 ]; then
        echo "ok   the site's own tests: site/$st, $(grep -c '^ok' <<<"$st_out") ok"
    else
        echo "FAIL the site's own tests: site/$st rc $st_rc (the site's build rc $s_rc)"
        grep -v '^ok' <<<"$st_out" | head -n 5 | sed 's/^/     /'; fails=$((fails + 1))
    fi
done
for mt in "$T/out-src"/mcp-server/tests/test_parity*.py "$T/out-src"/mcp-server/tests/test_server*.py; do
    [ -f "$mt" ] || { echo "FAIL the MCP server's tests: none in the export"; fails=$((fails + 1)); break; }
    mt_out=$(cd "$T/out-src" && python3 -I "$mt" 2>&1); mt_rc=$?
    if [ "$mt_rc" = 0 ]; then
        echo "ok   the MCP server's tests: mcp-server/tests/$(basename "$mt"), rc 0"
    else
        echo "FAIL the MCP server's tests: mcp-server/tests/$(basename "$mt") rc $mt_rc"
        grep -E '^(FAIL|ERROR):' <<<"$mt_out" | head -n 5 | sed 's/^/     /'; fails=$((fails + 1))
    fi
done
#@unit links
# a link of an exported markdown file to an internal path without a stub, or to a path the export lacks, stops the
# export; a link to a stubbed path does not; a stub that stands for a public path is refused
lkcase() {   # NAME WANT_STOPPED PATTERN FILE TEXT
    local name=$1 want=$2 pat=$3 file=$4 text=$5 out rc got=no want_rc=0
    git reset -q --hard "$base"
    mkdir -p "$(dirname "$file")"; printf '\n%s\n' "$text" >> "$file"; git add "$file"; git commit -q -m "test: $name"
    out=$(pe_check); rc=$?
    grep -qF -- "$pat" <<<"$out" && got=yes
    [ "$want" = yes ] && want_rc=1
    if [ "$got" = "$want" ] && [ "$rc" = "$want_rc" ]; then
        echo "ok   $name: stopped: $got"
    else
        echo "FAIL $name: stopped: $got (want $want), rc $rc"; sed 's/^/     /' <<<"$out" | head -n 8; fails=$((fails + 1))
    fi
}
lkcase "a link to an internal path without a stub (README.md)" yes \
    "LINK: README.md: lab/plans/2026-11-24-crc-flash-read-sources.md: an internal path without a stub" README.md \
    "[a plan](lab/plans/2026-11-24-crc-flash-read-sources.md)"
lkcase "a link to a path the export lacks (README.md)" yes "LINK: README.md: no/such/file.md: not in the export" README.md \
    "[nothing](no/such/file.md)"
lkcase "a link to a stubbed path (README.md, DECISIONS.md)" no "LINK:" README.md "[the log](DECISIONS.md)"
lkcase "a stub for a public path (lab/public-stubs/README.md)" yes "STUB: lab/public-stubs/README.md" \
    lab/public-stubs/README.md "a stub where a public file is"
git reset -q --hard "$base"
#@unit the reports' foot lines
# The reports of the forward commit of 2026-11-28 (the one that added their foot line): each report it changed
# differs only where a line named a document no longer published, and by the foot line itself
FOOT='2026-11-28: links to documents that are no longer published were removed or now point to the change log.'
fc=$(git log --format=%H -1 -S"$FOOT" -- reports)
out=$( [ -n "$fc" ] && git diff -U0 "$fc^" "$fc" -- reports | python3 -I -c '
import re, sys
foot = sys.argv[1]
ref = re.compile(r"DECISIONS|lab/plans/|lab/tools/|candidates/|pilot/|PROJECT\.md|reports/2026-11-(11-new-boards|17-h723-thermal|24-next-kind|24-pool-prechecks|24-what-carries)")
files, bad, f, hunk = set(), [], None, None
def done():
    if hunk is None: return
    rem, add = hunk
    if any(ref.search(l) for l in rem): return
    if not rem and all(l.strip() in ("", "*" + foot + "*") for l in add): return
    bad.append(f)
for line in sys.stdin.read().split("\n"):
    if line.startswith("+++ "):
        done(); hunk = None; f = line[6:]; files.add(f)
    elif line.startswith("@@"):
        done(); hunk = ([], [])
    elif hunk is not None and line.startswith("-") and not line.startswith("---"):
        hunk[0].append(line[1:])
    elif hunk is not None and line.startswith("+"):
        hunk[1].append(line[1:])
done()
print(len(files), len(set(bad)), " ".join(sorted(set(bad))))
' "$FOOT")
read -r n_rep n_bad which <<<"$out"
footed=$( [ -n "$fc" ] && git diff --name-only "$fc^" "$fc" -- reports | while read -r r; do grep -qxF "*$FOOT*" "$r" && echo "$r"; done | wc -l)
if [ -n "$fc" ] && [ "${n_rep:-0}" -gt 0 ] && [ "$n_bad" = 0 ] && [ "$footed" = "$n_rep" ]; then
    echo "ok   the reports of the forward commit ${fc:0:12}: $n_rep changed, each only where a line named a document no longer published, each with the foot line"
else
    echo "FAIL the reports of the forward commit ${fc:0:12}: ${n_rep:-0} changed, ${n_bad:-?} with another change ($which), $footed with the foot line"
    fails=$((fails + 1))
fi
#@unit the ledger's plan
# The ledger's plan (image-ledger.py --plan: what it would rebuild and the checksum each entry would hold,
# nothing built): a file that only builds the pools kind's images changed, so every real pools record and
# every pools concurrency record is one to hold. Each must have its kind's checksum (2026-11-27: the ledger
# took the pools kind's checksum for the concurrency records, whose fields are others, and stopped with a
# KeyError, in the full test only); a kind without a check of a record would be said as such and not planned
# (the made-up pools record has no images, so the plan names it as not rebuilt: that is expected).
git reset -q --hard "$base"
# (a line put in, not appended: an appended line of a list file is carried forward, B2)
sed -i '1a # test change' kinds/pools/configs.txt; git commit -q -am "test: kinds/pools/configs.txt (the plan)"
n_p=$(find records/pools -name '*.json' -exec jq -r 'select(.bench_commit != "'"$src"'") | input_filename' {} + | wc -l)
n_i=$(find records/pools-isr -name '*.json' 2>/dev/null | wc -l)
out=$(python3 lab/tools/image-ledger.py --plan 2>&1); rc=$?
got_p=$(grep -c '^would rebuild pools/' <<<"$out"); got_i=$(grep -c '^would rebuild pools-isr/' <<<"$out")
if [ "$rc" = 0 ] && ! grep -q 'Traceback\|pools concurrency records not rebuilt' <<<"$out" && [ "$got_p" = "$n_p" ] && [ "$got_i" = "$n_i" ]; then
    echo "ok   the ledger's plan after a pools build file changed: $got_p pools records and $got_i pools concurrency records to rebuild, each with its kind's checksum, rc 0"
else
    echo "FAIL the ledger's plan after a pools build file changed: $got_p of $n_p pools records, $got_i of $n_i pools concurrency records planned, rc $rc"
    sed 's/^/     /' <<<"$out" | grep -v '^     would rebuild' | tail -n 12; fails=$((fails + 1))
fi
git reset -q --hard "$base"
#@unit the ledger cache refused
# The cache of rebuild results is for this test's clones only (image-ledger.py --test-cache): without the flag a
# set VL_LEDGER_CACHE is refused; publish.sh refuses it too, and so do publish.sh and the export a committed ledger
# made with it (cache_used). publish.sh runs with --dry-run only and to a public repository that does not exist.
out=$(VL_LEDGER_CACHE=$T/c python3 lab/tools/image-ledger.py --plan 2>&1); rc=$?
out2=$(VL_LEDGER_CACHE=$T/c PUBLIC=$T/none bash lab/tools/publish.sh --dry-run 2>&1); rc2=$?
jq '. + {cache_used: {note: "test"}}' records/ledger/shared.json > "$T/led.json" && cp "$T/led.json" records/ledger/shared.json
git commit -q -am "test: a ledger made with the cache"
out3=$(PUBLIC=$T/none bash lab/tools/publish.sh --dry-run 2>&1); rc3=$?
out4=$(python3 lab/tools/public-export.py "$T/out-cached" 2>&1); rc4=$?
if [ "$rc" = 1 ] && grep -q "VL_LEDGER_CACHE is set: refused" <<<"$out" && [ "$rc2" = 2 ] && grep -q "VL_LEDGER_CACHE is set: refused" <<<"$out2" \
   && [ "$rc3" = 2 ] && grep -q "made with the test's cache" <<<"$out3" && [ "$rc4" = 1 ] && grep -q "made with the export test's cache" <<<"$out4" \
   && [ ! -e "$T/out-cached" ]; then
    echo "ok   the ledger's cache refused outside the test: image-ledger.py without --test-cache, publish.sh (the variable, a cached ledger), the export (a cached ledger)"
else
    echo "FAIL the ledger's cache outside the test: image-ledger.py rc $rc, publish.sh rc $rc2 / $rc3, export rc $rc4"
    printf '%s\n' "$out" "$out2" "$out3" "$out4" | tail -n 8 | sed 's/^/     /'; fails=$((fails + 1))
fi
git reset -q --hard "$base"
#@unit the ring buffers' build keys
# One build per build key (image-ledger.py fw_served(), fw_spread(); the reviewer's ruling, 2026-12-06), nothing
# built: the field list was read from verify-build.sh, run.sh and run_xcore.sh as their stored hashes hold them (a
# change to one of them fails here until the list is confirmed again); records alike but for a runtime mode share
# one build and a field more gives a build of its own; an entry served by another record's build compares that
# build with its OWN checksum (a wrong key gives "differs", never "match") and names the record built; with
# verify-build.sh or run.sh changed, each record is built on its own or by its mode as it is; with --no-build-keys (the
# night run) each on its own.
git reset -q --hard "$base"
mkdir -p "$T/keys"
out=$(python3 -I - "$T/keys" <<'PY' 2>&1
import hashlib, importlib.util, json, os, subprocess, sys
spec = importlib.util.spec_from_file_location("image_ledger", os.path.join("lab", "tools", "image-ledger.py"))
il = importlib.util.module_from_spec(spec)
spec.loader.exec_module(il)
work, bad = sys.argv[1], []
vb = os.path.join("lab", "tools", "verify-build.sh")
if hashlib.sha256(open(vb, "rb").read()).hexdigest() != il.VB_SHA256:
    bad.append("verify-build.sh is not the file VB_FIELDS was read from: confirm the list, then set VB_SHA256 anew")
if not il.run_scripts_known():
    bad.append("run.sh or run_xcore.sh is not the file the runtime modes were read from: confirm, then set RUN_SHA256 anew")
rec = json.loads(subprocess.run(["git", "show", "HEAD:records/stress/2026-12-02/nrf5340-rb-stress-block-20261201T191345Z.json"],
                                capture_output=True, text=True, check=True).stdout)
def put(name, **ch):
    with open(os.path.join(work, name), "w") as fh:
        json.dump(dict(rec, **ch), fh)
    return name
a = put("nrf5340-rb-stress-block-20990101T000000Z.json")
b = put("nrf5340-rb-stress-dma-20990101T000001Z.json")                 # another runtime mode: the same build
c = put("nrf5340-rb-stress-block-20990101T000002Z.json", opt="-O3")    # a field more: a build of its own
d = put("nrf5340-rb-stress-smp-20990101T000003Z.json")                 # a two-core mode: a build of its own
e = put("nrf5340-rb-stress-block-20990101T000004Z.json", params_at_runtime=False)
f = put("nrf5340-rb-stress-dma-20990101T000005Z.json", params_at_runtime=False)   # modes compiled in: one each
fw = rec["fw_sha256"]
mine = {n: fw for n in (a, b, c, d, e, f)}
s = il.fw_served(mine, work, vb)
want = {a: a, b: a, c: c, d: d, e: e, f: f}
if s != want:
    bad.append(f"the builds: {s}, want {want}")
got = {a: {"fw_sha256": fw, "result": "match", "rebuilt_sha256": fw, "toolchain_image": "t"}}
il.fw_spread(got, {a: a, b: a}, mine)
if got.get(b) != {"fw_sha256": fw, "result": "match", "rebuilt_sha256": fw, "toolchain_image": "t", "built_with": a}:
    bad.append(f"the entry served: {got.get(b)}")
other = "0" * 64   # a key that put a record of another image under a's build
got = {a: {"fw_sha256": fw, "result": "match", "rebuilt_sha256": fw, "toolchain_image": "t"}}
il.fw_spread(got, {a: a, c: a}, {a: fw, c: other})
if got[c].get("result") != "differs" or got[c].get("built_with") != a or got[c].get("fw_sha256") != other:
    bad.append(f"a wrong key's entry: {got[c]}")
got = {a: {"fw_sha256": fw, "result": "not checked", "note": "could not fetch"}}
il.fw_spread(got, {a: a, b: a}, mine)
if got[b] != {"fw_sha256": fw, "result": "not checked", "note": "could not fetch", "built_with": a}:
    bad.append(f"a build not checked, the entry served: {got[b]}")
vb2 = os.path.join(work, "verify-build.sh")
open(vb2, "w").write(open(vb).read() + "\n# changed\n")
if set(il.fw_served(mine, work, vb2).values()) != set(mine):
    bad.append("verify-build.sh changed: records shared a build")
if il.ledger_served(mine, work, vb, False) != {n: n for n in mine} or il.ledger_served(mine, work, vb, True) != want:
    bad.append("--no-build-keys (the night run): records shared a build, or the keys were not used without it")
print("\n".join(bad) if bad else "ok")
PY
)
printf '\n# test change\n' >> firmware/nrf5340-rb-stress/run.sh; git commit -q -am "test: run.sh"
out2=$(python3 -I - "$T/keys" <<'PY' 2>&1
import importlib.util, json, os, sys
spec = importlib.util.spec_from_file_location("image_ledger", os.path.join("lab", "tools", "image-ledger.py"))
il = importlib.util.module_from_spec(spec)
spec.loader.exec_module(il)
work = sys.argv[1]
mine = {n: "x" for n in os.listdir(work) if n.endswith(".json")}
s = il.fw_served(mine, work, os.path.join("lab", "tools", "verify-build.sh"))
print("ok" if s["nrf5340-rb-stress-dma-20990101T000001Z.json"] == "nrf5340-rb-stress-dma-20990101T000001Z.json" else f"shared: {s}")
PY
)
if [ "$(tail -n 1 <<<"$out")" = ok ] && grep -q "every record built on its own" <<<"$out" &&
   [ "$(tail -n 1 <<<"$out2")" = ok ] && grep -q "the stress records' modes count as they are" <<<"$out2"; then
    echo "ok   the ring buffers' build keys: two runtime modes share a build, a field more, a two-core mode or compiled-in modes each its own; an entry served compares its own checksum (a wrong key: differs) and names the record built; verify-build.sh or run.sh changed, or --no-build-keys: no shared build"
else
    echo "FAIL the ring buffers' build keys:"; printf '%s\n' "$out" "$out2" | sed 's/^/     /'; fails=$((fails + 1))
fi
git reset -q --hard "$base"
#@unit the fast check
# The fast check's own cases (--fast only; the reviewer, 2026-12-04): the export's per-file cache must not keep a
# finding past a change of anything it depends on. A base of their own: README.md with a made-up word on a line of its
# own, a line with a made-up embargoed word in embargo markup, and a link to a made-up public file; a C file of the
# CRC kind's proofs (no test source) that includes a made-up header. On it the cache is made (a check, ok), then one
# input is changed and committed: the check must stop on the unchanged file, and the cache's log must say that no
# finding was taken from it ("0 taken"): no cached ok survives. (The words are put together here, so that this file,
# which is exported, holds none of them.)
if [ "$FAST" = 1 ]; then
    git reset -q --hard "$base"
    rw="vlrule""testword"; rh="vlrule""_testhdr.h"; rt="vlrule""-target.md"
    pc=$(git ls-files kinds/crc/proof | grep -m1 '\.c$')
    printf '\nsee %s\nsecret %s <!-- embargo-line -->\nsee [the target](%s)\n' "$rw" "$me1" "$rt" >> README.md
    printf '# a made-up public file of the export test\n' > "$rt"
    printf '\n#include "%s"\n' "$rh" >> "$pc"
    git add -A README.md "$rt" "$pc" && git commit -q -m "test: the base of the fast check's cases"
    rbase=$(git rev-parse HEAD)
    last_run() { tail -n 1 "$VL_EXPORT_CACHE/runs.log"; }
    # fcase NAME WANT_PATTERN WANT_RC CHANGE...: on the base, the cache made; then CHANGE (committed), the check
    # must give WANT_RC and WANT_PATTERN, and the cache's log no finding taken. FC_PATH=N: a change of a list that acts
    # on paths only (not in RULES): the check must stop all the same, with the findings of every file but the list
    # itself from the cache (N made: 0 for site/embargo-paths.txt, which is never exported; 1 for
    # site/internal-paths.txt, an exported file whose text changed)
    fcase() {
        local name=$1 pat=$2 want_rc=$3 out rc run want_log=': 0 taken' said="no cached finding taken"; shift 3
        [ -n "${FC_PATH:-}" ] && want_log=", $FC_PATH made, 0 refused" said="every other file's findings from the cache"
        git reset -q --hard "$rbase"
        out=$(pe_check); rc=$?
        [ "$rc" = 0 ] || { echo "FAIL $name: the base does not pass, rc $rc"; sed 's/^/     /' <<<"$out" | tail -n 4; fails=$((fails + 1)); return; }
        "$@" || { echo "FAIL $name: the change failed"; fails=$((fails + 1)); return; }
        git add -A && git commit -q -m "test: $name"
        out=$(pe_check); rc=$?; run=$(last_run)
        if [ "$rc" = "$want_rc" ] && grep -q -- "$pat" <<<"$out" && grep -q -- "$want_log" <<<"$run"; then
            echo "ok   fast check: $name: rc $rc, $said"
        else
            echo "FAIL fast check: $name: rc $rc (want $want_rc), '$pat' $(grep -q -- "$pat" <<<"$out" && echo found || echo 'not found'), cache: $run"
            sed 's/^/     /' <<<"$out" | tail -n 4; fails=$((fails + 1))
        fi
    }
    fcase "a word added to the embargo list (site/embargo.txt)" "EMBARGO: README.md:" 1 \
        sh -c "printf '%s\n' '$rw' >> site/embargo.txt"
    fcase "a name added to the session names (site/session-names.txt)" "SESSION NAME: README.md:" 1 \
        sh -c "printf '%s\n' '$rw' >> site/session-names.txt"
    fcase "a pattern added to the held names (site/held-names.txt)" "HELD NAME: README.md:" 1 \
        sh -c "printf '%s\n' '$rw' >> site/held-names.txt"
    FC_PATH=0 fcase "a path made embargoed (site/embargo-paths.txt)" "LINK: README.md: $rt: not in the export" 1 \
        sh -c "printf '%s\n' '$rt' >> site/embargo-paths.txt"
    FC_PATH=1 fcase "a path made internal (site/internal-paths.txt)" "LINK: README.md: $rt: an internal path without a stub" 1 \
        sh -c "printf '%s\n' '$rt' >> site/internal-paths.txt"
    fcase "the embargo markup no longer stripped (site/embargo_strip.py)" "EMBARGO: README.md:" 1 \
        sed -i 's/^    text = _BLOCK.sub("", text)$/    return text/' site/embargo_strip.py
    fcase "a header added to the GPL headers' list (kinds/protobuf/held/gpl-headers.txt)" "LICENCE: $pc: includes a GPL-3.0-only header" 1 \
        sh -c "printf '* %s\n' '$rh' >> kinds/protobuf/held/gpl-headers.txt"
    fcase "the check itself changed (lab/tools/public-export.py)" "files clean" 0 \
        sh -c "printf '\n# a test change\n' >> lab/tools/public-export.py"
    # an environment variable VL_* (RULES): the same check with one more set, nothing taken
    git reset -q --hard "$rbase"; pe_check > /dev/null
    out=$(VL_RULETEST=1 python3 lab/tools/public-export.py --check 2>&1); rc=$?
    if [ "$rc" = 0 ] && grep -q ': 0 taken' <<<"$(last_run)"; then
        echo "ok   fast check: an environment variable VL_* set: rc 0, no cached finding taken"
    else
        echo "FAIL fast check: an environment variable VL_* set: rc $rc, cache: $(last_run)"; fails=$((fails + 1))
    fi
    # what the check reads is the file at HEAD: an embargoed word written into README.md but not committed, then
    # staged, reads as before (the cached findings of HEAD's file, which is unchanged); committed, the check stops
    git reset -q --hard "$rbase"; pe_check > /dev/null
    printf '\nsee %s\n' "$me1" >> README.md
    out1=$(pe_check); rc1=$?; run1=$(last_run)
    git add README.md
    out2=$(pe_check); rc2=$?; run2_=$(last_run)
    git commit -q -m "test: an embargoed word in README.md"
    out3=$(pe_check); rc3=$?; run3=$(last_run)
    if [ "$rc1" = 0 ] && [ "$rc2" = 0 ] && grep -q ', 0 made' <<<"$run1" && grep -q ', 0 made' <<<"$run2_" \
       && [ "$rc3" = 1 ] && grep -q "EMBARGO: README.md:" <<<"$out3" && grep -q ', 1 made' <<<"$run3"; then
        echo "ok   fast check: a change not committed (in the working tree, then staged) is not read; committed, its file is read again and stops the export"
    else
        echo "FAIL fast check: what is read: rc $rc1/$rc2/$rc3; cache: $run1 / $run2_ / $run3"; fails=$((fails + 1))
    fi
    # a planted entry: under the key of README.md as it is now (with the word), the findings of README.md before
    # (clean), with their own key: refused, and the check stops as it must
    python3 -I - "$VL_EXPORT_CACHE/files.json" <<'PY'
import hashlib, importlib.util, json, subprocess, sys
s = importlib.util.spec_from_file_location("pe", "lab/tools/public-export.py"); pe = importlib.util.module_from_spec(s); s.loader.exec_module(pe)
rules = pe.fast_rules(pe.gpl_headers())
def key(rev):
    raw = subprocess.run(["git", "show", f"{rev}:README.md"], capture_output=True, check=True).stdout
    return hashlib.sha256(json.dumps([rules, "README.md", hashlib.sha256(raw).hexdigest()]).encode()).hexdigest()
d = json.load(open(sys.argv[1])); mine = d["by_rules"][rules]
mine[key("HEAD")] = mine[key("HEAD~1")]
json.dump(d, open(sys.argv[1], "w"))
PY
    out=$(pe_check); rc=$?
    if [ "$rc" = 1 ] && grep -q "EMBARGO: README.md:" <<<"$out" && grep -q ', 1 refused' <<<"$(last_run)"; then
        echo "ok   fast check: a planted entry (a clean file's findings under the key of the changed one): refused, the check stops"
    else
        echo "FAIL fast check: a planted entry: rc $rc, cache: $(last_run)"; fails=$((fails + 1))
    fi
    git reset -q --hard "$base"
fi

#@unit the ledger cases
# The same-image rule for CRC records (method.html#log-2026-11-22-same-image): two made-up
# records of a real build of this commit, on a base of their own.
if [ "$QUICK" != 1 ]; then
    B=stm32g0b1
    run2() { nice -n 10 taskset -c 0-3 "$@"; }
    # the ledgers of the clone take rebuild results from a cache (image-ledger.py --test-cache, class Cache: the
    # key covers everything a rebuild reads): each make rebuilds what the case changed. VL_TEST_LEDGER_CACHE=DIR
    # keeps it across runs (a warm run); by default it is the clone's and goes with it. The fetch case runs
    # without it, and the last cases check it (warm, off, a planted entry).
    # --fast: the cache is kept across runs (VL_TEST_LEDGER_CACHE, default ~/vl-scratch/ledger-cache), so a rebuild a
    # run made before is not made again; the slow run reads none but its own (the clone's), and proves the cache
    # with the case "the cache, off"
    if [ "$FAST" = 1 ]; then LCACHE=${VL_TEST_LEDGER_CACHE:-$HOME/vl-scratch/ledger-cache}; else LCACHE=$T/ledger-cache; fi
    mkdir -p "$LCACHE"
    # the ledger entries of this run taken from the cache and rebuilt (each "cache (...):" line of image-ledger.py)
    led_count() { grep -h '^cache (' "$@" 2>/dev/null | grep -oE '[0-9]+ (from the cache|to rebuild)' >> "$T/led-counts"; }
    # (the library mirror: filled and checked before the first case, above the units)
    git reset -q --hard "$src"
    export VL_CRC_LIBS_FROM=$T/libs
    cp -a "${VL_CRC_LIBS_FROM_HOST:-$HOME/vl-next/kind-crc}" "$T/libs" 2>/dev/null || mkdir -p "$T/libs"
    if ! (cd kinds/crc/bench && LIBS=$T/libs run2 bash onebuild.sh table "$B") > "$T/build.log" 2>&1; then
        echo "FAIL the CRC images of $B could not be built: $(tail -n 2 "$T/build.log" | tr '\n' ' ')"; fails=$((fails + 1))
    else
        mkdir -p "records/crc/$B"
        python3 -I lab/tools/test-crc-records.py "kinds/crc/build/v2/$B" "records/crc/$B" "${src:0:12}"
        git clean -qfdx kinds/crc/build
        git add records/crc && git commit -q -m "test: two made-up CRC records of a build"
        base2=$(git rev-parse HEAD)
        # ccase NAME WANT_ETL WANT_ZLIB [TEXT]: the check after the changes committed so far
        ccase() {
            local name=$1 we=$2 wz=$3 want=${4:-} out rc ge=no gz=no
            out=$(pe_check); rc=$?
            grep -q "^    .*: .*adapter_etl_crc32_t256" <<<"$out" && ge=yes
            grep -q "^    .*: .*adapter_zlib_crc32" <<<"$out" && gz=yes
            local want_rc=0
            { [ "$we" = yes ] || [ "$wz" = yes ]; } && want_rc=1
            if [ "$ge" = "$we" ] && [ "$gz" = "$wz" ] && [ "$rc" = "$want_rc" ] && { [ -z "$want" ] || grep -q "$want" <<<"$out"; }; then
                echo "ok   $name: etl stopped: $ge, zlib stopped: $gz"
            else
                echo "FAIL $name: etl stopped: $ge (want $we), zlib stopped: $gz (want $wz), rc $rc"
                sed 's/^/     /' <<<"$out"; fails=$((fails + 1))
            fi
        }
        # lcase NAME: after a recorded host fix the ledger is no longer of HEAD's test sources (it is held by
        # their checksum, the host side included): exactly the ledger-held records stop, with that message,
        # per commit, and nothing else of the CRC kind does (the made-up records of this commit pass, and so do
        # records of another commit with HEAD's test sources, which the ledger does not hold). The expected
        # groups come from the clone's ledger: its crc/ entries whose record is still there, by their commit.
        lcase() {
            local name=$1 out rc groups bad=0 c n total=0
            # not the ledger's entries of records an archived series covers: the export holds those by the archive
            groups=$(led_json shown | jq -r '.records | keys[] | select(startswith("crc/"))' |
                while read -r e; do [ -f "records/$e" ] && echo "$e"; done | not_archived |
                while read -r e; do jq -r '.bench_commit[0:12]' "records/$e"; done |
                grep -v "^${src:0:12}$" | sort | uniq -c)
            out=$(pe_check); rc=$?
            [ "$rc" = 1 ] || bad=1
            while read -r n c; do
                [ -n "$c" ] || continue
                total=$((total + n))
                grep -q "RECORDS: $n under records/crc/ name commit $c" <<<"$out" || bad=1
                grep -q "^ *$n: no rebuild from the sources of HEAD in records/ledger" <<<"$out" || bad=1
            done <<<"$groups"
            [ "$(grep -c 'RECORDS: .* under records/crc/' <<<"$out")" = "$(grep -c . <<<"$groups")" ] || bad=1
            grep -q "^    .*: .*adapter_etl_crc32_t256\|^    .*: .*adapter_zlib_crc32" <<<"$out" && bad=1
            if [ "$bad" = 0 ]; then
                echo "ok   $name: the $total ledger-held records stop until the ledger is made again ($(echo $groups))"
            else
                echo "FAIL $name: expected the ledger-held records to stop, by commit ($(echo $groups)), and nothing else, rc $rc"
                sed 's/^/     /' <<<"$out"; fails=$((fails + 1))
            fi
        }
        ledger_() {   # the ledger's files made from the tree, committed; what came from the cache, and the time
            local t0=$SECONDS
            VL_LEDGER_CACHE=$LCACHE run2 python3 lab/tools/image-ledger.py --test-cache > "$T/ledger.log" 2>&1 || {
                # the lines that say why, not the log's last lines (a later MATCH)
                why=$(grep -E ': (DIFFERS|build failed|could not|not a record|commit .* cannot|toolchain image .* not present)|^could not fetch|lacks' "$T/ledger.log" | head -n 5)
                echo "     image-ledger.py: ${why:-$(tail -n 3 "$T/ledger.log")}" | cut -c1-400; }
            echo "     ledger made in $((SECONDS - t0)) s; $(grep -h '^cache (' "$T/ledger.log" | sed 's/^cache ([^)]*): //')"
            led_count "$T/ledger.log"
            grep -h '^([a-z0-9 -]*: [0-9]* records, ' "$T/ledger.log" | sed 's/^/       /'
            git add -A records/ledger $(ls -d records/*/held/ledger 2>/dev/null) && git commit -q -m "test: ledger"
        }
        change() { printf '\n/* test change */\n' >> "$1"; git commit -q -am "test: $1"; }
        # not_archived: of the record paths (under records/) on stdin, those no archive entry of the record's
        # commit covers (public-export.py archived() and under(), as the export and image-ledger.py hold them)
        not_archived() {
            python3 -I -c '
import importlib.util, json, sys
s = importlib.util.spec_from_file_location("pe", "lab/tools/public-export.py"); pe = importlib.util.module_from_spec(s)
s.loader.exec_module(pe); arch = pe.archived()
for n in sys.stdin.read().split():
    c = json.load(open("records/" + n)).get("bench_commit", "")[:12]
    if not any(pe.under(n, e) for e in arch.get(c, [])):
        print(n)'
        }

        ccase "CRC: two records of this commit" no no
        git reset -q --hard "$base2"; change kinds/crc/adapter_etl.cpp
        ccase "CRC: an image file changed, no ledger" yes yes "no rebuild from the sources of HEAD"
        ledger_
        # every CRC record of the clone is now of another commit than HEAD: the two
        # made-up ones (they replace two real ones of the board) and the real ones
        n_crc=$( (cd records && find crc -name '*.json') | not_archived | wc -l)
        ccase "CRC: the same change, the ledger says every image is the same" no no \
            "0 CRC records ($n_crc more of other commits whose images this tree builds)"
        # image-ledger.py --changed (the two tracks, B1 and B2): after a change that is carried forward (a new key
        # appended to kinds/crc/configs.txt), a CRC record changed (a byte that is no checksum): only its unit's ledger
        # file is written, made again whole from HEAD's sources; every other ledger file stays as it was, byte for
        # byte; the export takes every record
        s1=$(git rev-parse HEAD)
        printf 'adapter_vlcarry   c   a made-up configuration\n' >> kinds/crc/configs.txt
        rn=$(jq -r '.records | keys[]' $(git ls-files 'records/ledger/crc/*.json') | head -n 1)
        printf ' ' >> "records/$rn"
        git commit -q -am "test: a carried change and a changed record"
        VL_LEDGER_CACHE=$LCACHE run2 python3 lab/tools/image-ledger.py --test-cache --changed "$s1" > "$T/changed.log" 2>&1; crc_rc=$?
        written=$(git status --porcelain records/ledger | awk '{print $2}')
        git add -A records/ledger && git commit -q -m "test: the ledger, --changed"
        out=$(pe_check); rc=$?
        if [ "$crc_rc" = 0 ] && grep -q "1 records new or changed; .* 1 are among them" "$T/changed.log" &&
           grep -q "1 ledger files written (1 of them made again whole)" "$T/changed.log" && [ "$(wc -w <<<"$written")" = 1 ] &&
           grep -q "\"$rn\"" $written && [ "$rc" = 0 ]; then
            echo "ok   CRC: image-ledger.py --changed after a carried change: one file made again whole ($written), the others as they were, the export takes them"
        else
            echo "FAIL CRC: image-ledger.py --changed after a carried change: rc $crc_rc, written: ${written:-none}, export rc $rc"
            sed 's/^/     /' "$T/changed.log" | tail -n 6; sed 's/^/     /' <<<"$out" | tail -n 4; fails=$((fails + 1))
        fi
        git reset -q --hard "$s1"   # the cases below go on from the ledger made above
        change kinds/crc/ref_crc.h
        ccase "CRC: a ledger made from another tree is not taken" yes yes "no rebuild from the sources of HEAD"
        git reset -q --hard "$base2"
        sed -i 's/#define NAME    "zlib crc32"$/#define NAME    "zlib crc32 (test)"/' kinds/crc/adapter_zlib.c
        git commit -q -am "test: zlib's adapter builds another image"
        ledger_
        ccase "CRC: one adapter's images changed: its records stop, no others" no yes "HEAD builds another image"
        git reset -q --hard "$base2"
        before=$(git rev-parse HEAD:kinds/crc/bench/run-crc.py)
        printf '\n# test change\n' >> kinds/crc/bench/run-crc.py; git commit -q -am "test: the runner"
        ccase "CRC: the runner changed, no recorded fix" yes yes "host side of the CRC kind"
        after=$(git rev-parse HEAD:kinds/crc/bench/run-crc.py)
        python3 -I lab/tools/test-crc-records.py --fix records/host-fixes.json kinds/crc/bench/run-crc.py "$before" "$after"
        git commit -q -am "test: a recorded host fix of the runner"
        lcase "CRC: the runner changed, with a recorded fix, ledger of before"
        ledger_
        ccase "CRC: the runner changed, with a recorded fix, ledger made again" no no
        git reset -q --hard "$base2"; change kinds/crc/repeat.sh
        ccase "CRC: repeat.sh changed (no test source)" no no
        git reset -q --hard "$base2"
        before=$(git rev-parse HEAD:kinds/crc/bench/crcverify.sh)
        printf '\n# test change\n' >> kinds/crc/bench/crcverify.sh; git commit -q -am "test: the check of a record"
        ccase "CRC: crcverify.sh changed, no recorded fix" yes yes "host side of the CRC kind"
        after=$(git rev-parse HEAD:kinds/crc/bench/crcverify.sh)
        python3 -I lab/tools/test-crc-records.py --fix records/host-fixes.json kinds/crc/bench/crcverify.sh "$before" "$after"
        git commit -q -am "test: a recorded host fix of the check"
        lcase "CRC: crcverify.sh changed, with a recorded fix, ledger of before"
        ledger_
        ccase "CRC: crcverify.sh changed, with a recorded fix, ledger made again" no no
        # pools (the ledger's pools/ entries, image-ledger.py): a file that only builds images (configs.txt)
        # changed; without a ledger the pools records stop, with one made again from this tree they stand (the
        # made-up pools record, which has no images, is taken out first)
        # pcase NAME WANT_POOLS_STOPPED WANT_ISR_STOPPED TEXT [ISR_TEXT]: the pools concurrency records are built
        # from the pools kind's sources too, so the same change touches them. ISR_TEXT "each: WHY": the export
        # lists the pools concurrency records commit by commit (bundle 300's of one, bundle 301's of another),
        # so "<n>: WHY" must be there for the number of records of each commit ($isr_each)
        pcase() {
            local name=$1 want=$2 want_i=$3 text=$4 text_i=${5:-} out rc got=no got_i=no want_rc=0
            out=$(pe_check); rc=$?
            grep -q "under records/pools/ name commit" <<<"$out" && got=yes
            grep -q "under records/pools-isr/ name commit" <<<"$out" && got_i=yes
            { [ "$want" = yes ] || [ "$want_i" = yes ]; } && want_rc=1
            if [ "$got" = "$want" ] && [ "$got_i" = "$want_i" ] && [ "$rc" = "$want_rc" ] && grep -q "$text" <<<"$out" &&
               { [ -z "$text_i" ] || isr_text "$text_i" "$out"; }; then
                echo "ok   $name: pools records stopped: $got, pools concurrency records stopped: $got_i"
            else
                echo "FAIL $name: pools records stopped: $got (want $want), pools concurrency records stopped: $got_i (want $want_i), rc $rc"
                sed 's/^/     /' <<<"$out"; fails=$((fails + 1))
            fi
        }
        isr_text() {   # TEXT OUT: TEXT in OUT, or with "each: WHY" a line " <n>: WHY" for each commit's n
            case $1 in
              "each: "*) local c; for c in $isr_each; do grep -q " $c: ${1#each: }" <<<"$2" || return 1; done ;;
              *) grep -q "$1" <<<"$2" ;;
            esac
        }
        git reset -q --hard "$base2"
        if git cat-file -e HEAD:records/pools/stm32g474/adapter_test.json 2>/dev/null; then
            git rm -q records/pools/stm32g474/adapter_test.json; git commit -q -m "test: without the made-up pools record"
        fi
        n_pools=$(git ls-files records/pools | grep -c '\.json$')
        n_isr=$(git ls-files records/pools-isr | grep -c '\.json$')
        isr_each=$(git ls-files records/pools-isr | grep '\.json$' | xargs jq -r .bench_commit | sort | uniq -c | awk '{print $1}')
        # (a line put in, not appended: an appended line of a list file is carried forward, B2)
        sed -i '1a # test change' kinds/pools/configs.txt; git commit -q -am "test: kinds/pools/configs.txt"
        pcase "pools: configs.txt changed, no ledger" yes yes "$n_pools: no rebuild from the sources of HEAD" "each: no rebuild from the sources of HEAD"
        ledger_
        pcase "pools: configs.txt changed, the ledger made again" no no "0 pools records ($n_pools more of other commits" \
            "0 pools concurrency records ($n_isr more of other commits"
        base3=$(git rev-parse HEAD)
        # a fetch that fails: no mirror, no library at hand, no transport but file: every rebuild fails at its
        # fetch; the held records stop, each with "could not fetch", none as "HEAD builds another image"
        ( export GIT_CONFIG_COUNT=0 VL_CRC_LIBS_FROM=$T/none VL_POOLS_LIBS_FROM=$T/none VL_TIMERS_LIBS_FROM=$T/none VL_PROTOBUF_LIBS_FROM=$T/none; unset VL_LIB_MIRROR VL_LIBS_FROM
          run2 python3 lab/tools/image-ledger.py > "$T/ledger-nofetch.log" 2>&1 )
        git add -A records/ledger $(ls -d records/*/held/ledger 2>/dev/null) && git commit -q -m "test: a ledger whose fetches failed"
        out=$(pe_check); rc=$?
        why=$(grep -E '^ +[0-9]+: ' <<<"$out")
        n_led=$(led_json shown | jq '.records | length')
        n_nf=$(led_json shown | jq '[.records[] | select(.result == "not checked" and (.note | startswith("could not fetch the libraries")))] | length')
        if [ "$rc" = 1 ] && [ -n "$why" ] && ! grep -qv "could not fetch the libraries" <<<"$why" && [ "$n_nf" = "$n_led" ] && [ "$n_led" -gt 0 ]; then
            echo "ok   a fetch that fails: all $n_led ledger entries \"could not fetch\", the export stops them as such, none \"builds another image\""
        else
            echo "FAIL a fetch that fails: $n_nf of $n_led ledger entries \"could not fetch\", rc $rc; the reasons:"
            sed 's/^/     /' <<<"$why" | cut -c1-300; tail -n 5 "$T/ledger-nofetch.log" | sed 's/^/     /'; fails=$((fails + 1))
        fi
        # the pools concurrency kind's check of a record (kinds/pools-isr/bench/isrverify.sh) as a control: an image
        # source of that kind alone changed so that every image's flash bytes change (the result block's magic
        # number in main.c); with the ledger of before its records stop for want of a rebuild, the pools records
        # stand; with the ledger made again every one of them stops as one HEAD builds another image of
        git reset -q --hard "$base3"
        sed -i 's/^#define RESULT_MAGIC 0x564C4931u/#define RESULT_MAGIC 0x564C4932u/' kinds/pools-isr/main.c
        git commit -q -am "test: kinds/pools-isr/main.c, other flash bytes"
        pcase "pools concurrency: an image source changed, ledger of before" no yes "0 pools records ($n_pools more of other commits" \
            "each: no rebuild from the sources of HEAD"
        ledger_
        pcase "pools concurrency: an image source changed, the ledger made again" no yes "0 pools records ($n_pools more of other commits" \
            "each: HEAD builds another image"
        # the cache itself: made again from the same tree, warm (every result from the cache) and without the
        # cache, the ledger is the one committed, byte for byte but for the note that a cache was used and the
        # commit it names: ledger_ committed the ledger, so it names the commit before HEAD, a new one names
        # HEAD; the two commits differ in the ledger's files only (the sources_* checksums are compared)
        [ -z "$(git diff --name-only HEAD~1 HEAD | grep -vE '^records/(ledger/|[^/]+/held/ledger/)')" ] && [ "$(jq -r .commit records/ledger/shared.json)" = "$(git rev-parse HEAD~1)" ] \
            || { echo "FAIL the cache: HEAD is not the commit of the ledger alone"; fails=$((fails + 1)); }
        same_led() { [ "$(jq -r .commit "$1")" = "$(git rev-parse HEAD)" ] &&
                     diff <(jq -S 'del(.cache_used, .commit)' "$1") <(led_json all | jq -S 'del(.cache_used, .commit)') > /dev/null; }
        VL_LEDGER_CACHE=$LCACHE run2 python3 lab/tools/image-ledger.py --test-cache --out "$T/warm.json" > "$T/warm.log" 2>&1
        line=$(grep -h '^cache (' "$T/warm.log" | sed 's/^cache ([^)]*): //'); led_count "$T/warm.log"
        if same_led "$T/warm.json" && ! grep -qv ' 0 to rebuild$' <<<"$(tr ';' '\n' <<<"$line" | sed 's/^ //')"; then
            echo "ok   the cache, warm: every result from it ($line), the ledger the committed one"
        else
            echo "FAIL the cache, warm: $line; the same ledger: $(same_led "$T/warm.json" && echo yes || echo no)"; fails=$((fails + 1))
        fi
        t0=$SECONDS
        if [ "$FAST" = 1 ]; then
            echo "skip the cache, off: left out with --fast (the slow run makes the ledger without the cache and compares)"
        else
        run2 python3 lab/tools/image-ledger.py --out "$T/off.json" > "$T/off.log" 2>&1
        if same_led "$T/off.json" && ! grep -q '^cache (' "$T/off.log" && ! jq -e .cache_used "$T/off.json" > /dev/null; then
            echo "ok   the cache, off: the ledger made without it ($((SECONDS - t0)) s) is the committed one"
        else
            echo "FAIL the cache, off: the ledger made without it is not the committed one"; diff <(jq -S 'del(.cache_used, .commit)' "$T/off.json") \
                <(led_json all | jq -S 'del(.cache_used, .commit)') | head -n 8 | sed 's/^/     /'; fails=$((fails + 1))
        fi
        fi
        # a planted entry: under the key of a pools concurrency record at HEAD, the entry of that record at the
        # tree before the change of main.c (another key) with the verdict of before ("match"); it must not be used (the record
        # DIFFERS at HEAD), and the ledger must be the one without the cache
        r=$(git ls-files records/pools-isr | grep '\.json$' | head -n 1)
        keyof() {   # the cache key of record $r at the tree of HEAD
            python3 -I - "$LCACHE" "$r" <<'EOF'
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("image_ledger", os.path.join("lab", "tools", "image-ledger.py"))
il = importlib.util.module_from_spec(spec); spec.loader.exec_module(il)
c = il.Cache(sys.argv[1])
print(c.key("pools-isr", os.path.join(il.ROOT, il.KIND_VERIFY["pools-isr"][0]), open(sys.argv[2], "rb").read()))
EOF
        }
        k_now=$(keyof); here=$(git rev-parse HEAD); git checkout -q "$base3"; k_before=$(keyof); git checkout -q "$here"
        n=${r#records/}; mkdir -p "$LCACHE/${k_now:0:2}"
        led_json all | jq --arg k "$k_before" --arg n "$n" '{key: $k, entry: (.records[$n] + {result: "match"} | del(.note))}' \
            > "$LCACHE/${k_now:0:2}/$k_now.json"
        VL_LEDGER_CACHE=$LCACHE run2 python3 lab/tools/image-ledger.py --test-cache --out "$T/poison.json" > "$T/poison.log" 2>&1
        line=$(grep -h '^cache (' "$T/poison.log" | sed 's/^cache ([^)]*): //'); led_count "$T/poison.log"
        if [ "$k_now" != "$k_before" ] && same_led "$T/poison.json" && [ "$(jq -r --arg n "$n" '.records[$n].result' "$T/poison.json")" = differs ] \
           && grep -q '1 entries refused' <<<"$line" && grep -q "pools-isr $((n_isr - 1)) from the cache, 1 to rebuild" <<<"$line"; then
            echo "ok   the cache, a planted entry under another tree's key ($n, \"match\"): refused, the record rebuilt: differs ($line)"
        else
            echo "FAIL the cache, a planted entry: $line; $n: $(jq -r --arg n "$n" '.records[$n].result' "$T/poison.json")"; fails=$((fails + 1))
        fi
    fi
fi
#@unit held names
# a held configuration's name (a made-up one the clone's site/held-names.txt holds, above) in an exported file
# stops the export, which names the file and the line: in the record ledger, in a site source file, in a file name;
# MicroPB (C++), a shown library whose name a held one shares, does not
hname=$mh   # the made-up held name (above)
hcase() {   # NAME FILE WANT_STOPPED TEXT [json: TEXT goes into the JSON file as the first record's note]
    local name=$1 file=$2 want=$3 text=$4 how=${5:-} out rc got=no want_rc=0
    git reset -q --hard "$base"
    mkdir -p "$(dirname "$file")"
    if [ "$how" = json ]; then
        jq --arg t "$text" '.records[(.records | keys[0])].note = $t' "$file" > "$file.new" && mv "$file.new" "$file"
    else
        printf '\n%s\n' "$text" >> "$file"
    fi
    git add "$file"; git commit -q -m "test: $name"
    out=$(pe_check); rc=$?
    grep -q "HELD NAME: $file" <<<"$out" && got=yes
    [ "$want" = yes ] && want_rc=1
    if [ "$got" = "$want" ] && [ "$rc" = "$want_rc" ]; then
        echo "ok   $name: stopped: $got"
    else
        echo "FAIL $name: stopped: $got (want $want), rc $rc"; grep -E "HELD NAME|held names" <<<"$out" | head -n 5 | sed 's/^/     /'; fails=$((fails + 1))
    fi
}
hcase "held name: in the record ledger (records/ledger/shared.json)" records/ledger/shared.json yes "$hname" json
hcase "held name: in a site source file (site/build.py)" site/build.py yes "# $hname"
hcase "held name: in a file's name" "kinds/protobuf/notes-$hname.md" yes "notes"
hcase "held name: MicroPB (C++), a shown library (README.md)" README.md no "MicroPB (C++), pb_micropb_cpp, micropb_cpp"
hcase "held name: in a path left out (lab/drafts)" lab/drafts/test-held-name.md no "$hname"
#@unit the prefilter
# The prefilter (public-export.py prefilter(); step 2 of the fast check, 2026-12-05): a finding of the line-by-line
# search is never lost because grep did not name the file. Each case puts a made-up embargoed word, session name or
# held name into a public file in a form that grep and Python read differently (capitals, a byte outside ASCII, a line
# that only Python splits, markup that the export unwraps, a held pattern with anchors or a bracket expression, a list
# word outside ASCII, which turns the prefilter off); the check must stop and name the file, run with
# VL_EXPORT_PREFILTER_VERIFY=1 (a finding in a file the prefilter left out would stop it with "prefilter:").
# (The words are put together here, so that this file, which is exported, holds none of them.)
pfcase() {   # NAME FILE PATTERN TEXT (printf %b) [LIST LINE: the line added to the list file first]
    local name=$1 file=$2 pat=$3 text=$4 list=${5:-} line=${6:-} out rc
    git reset -q --hard "$base"
    [ -n "$list" ] && printf '%s\n' "$line" >> "$list"
    mkdir -p "$(dirname "$file")"; printf '\n%b\n' "$text" >> "$file"
    git add "$file" ${list:+"$list"}; git commit -q -m "test: $name"
    out=$(VL_EXPORT_PREFILTER_VERIFY=1 pe_check); rc=$?
    if [ "$rc" = 1 ] && grep -qF -- "$pat" <<<"$out" && ! grep -q "prefilter:" <<<"$out"; then
        echo "ok   prefilter: $name: stopped"
    else
        echo "FAIL prefilter: $name: rc $rc, '$pat' $(grep -qF -- "$pat" <<<"$out" && echo found || echo 'not found')"
        grep -E "prefilter:|EMBARGO|SESSION|HELD" <<<"$out" | head -n 4 | sed 's/^/     /'; fails=$((fails + 1))
    fi
}
sn=$(grep -v '^#' site/session-names.txt | sed -n 1p)
pfcase "an embargoed word in capitals (README.md)" README.md "EMBARGO: README.md:" "see ${me1^^}"
pfcase "an embargoed word in a file with a byte outside ASCII (README.md)" README.md "EMBARGO: README.md:" "\xc3\xa6 $me2"
pfcase "a session name in mixed case after a form feed (README.md)" README.md "SESSION NAME: README.md:" "x\x0cby ${sn^}"
pfcase "a held name in markup the export unwraps (README.md)" README.md "HELD NAME: README.md:" \
    "<!-- public-only\nnotes on $mh\n-->"
pfcase "a held pattern with anchors, on a line ending in CR (site/build.py)" site/build.py "HELD NAME: site/build.py:" \
    "VLPF""_Anchor\r" site/held-names.txt "^vlpf""[-_]anchor\$"
pfcase "a held pattern with a bracket expression of letters, in capitals (site/build.py)" site/build.py \
    "HELD NAME: site/build.py:" "# VLPFBR""BKET" site/held-names.txt "vlpfbr""[a-c]ket"
pfcase "an embargoed word outside ASCII: no prefilter (README.md)" README.md "EMBARGO: README.md:" \
    "see vlpf\xc3\xb8word" site/embargo.txt "$(printf 'vlpf\xc3\xb8word')"
#@unit the export of the tree: held configurations, ledger files, units, gate, rebuilds
# The Protocol Buffers kind's held configurations (kinds/protobuf/held, records/protobuf/held; the reviewer's ruling
# (a), 2026-11-30): the export of the tree holds no held path and no file that names a held configuration
# (site/held-names.txt); and, in the full run, the shown configurations' records rebuild from
# the exported tree alone (protoverify.sh, VL_TREE=1, the libraries copied without the held ones), image for image.
git reset -q --hard "$base"
rm -rf "$T/out-pb"
if python3 lab/tools/public-export.py "$T/out-pb" > /dev/null 2>&1; then
    hp=$(cd "$T/out-pb" && find kinds/protobuf/held records/protobuf/held 2>/dev/null | head -3)
    hn=$(cd "$T/out-pb" && grep -rliE -f <(grep -v '^#' "$T/r/site/held-names.txt" | sed '/^$/d') . | head -5)
    if [ -z "$hp" ] && [ -z "$hn" ]; then
        echo "ok   the export holds no held configuration's path or name (site/held-names.txt)"
    else
        echo "FAIL the export holds held paths (${hp:-none}) or names in: ${hn:-none}"; fails=$((fails + 1))
    fi
# the ledger's files per unit (lab/tools/ledgerfiles.py; step 3.2, 2026-12-04): every entry is in the file its map
# gives it (records/ledger/units.tsv and the held twins), and every record the ledger would rebuild (image-ledger.py
# --plan) has exactly one entry
lo=$(git reset -q --hard "$base" && python3 -I - <<'PY'
import json, subprocess, sys
sys.path.insert(0, "lab/tools")
import ledgerfiles as lf
m, bad, seen = lf.maps(), [], {}
for f, d in lf.read(None):
    for n in d["records"]:
        if lf.file_of(n, m) != f:
            bad.append(f"{n} in {f}, its file {lf.file_of(n, m)}")
        seen[n] = seen.get(n, 0) + 1
plan = [l.split()[2] for l in subprocess.run([sys.executable, "-I", "lab/tools/image-ledger.py", "--plan"], capture_output=True,
        text=True).stdout.splitlines() if l.startswith("would rebuild ") and len(l.split()) > 2 and l.split()[2].endswith(".json")]
bad += [f"{n}: no entry" for n in plan if n not in seen] + [f"{n}: {c} entries" for n, c in seen.items() if c > 1]
print(f"{len(seen)} entries in {len(lf.read(None))} files, {len(plan)} records to rebuild; " + ("; ".join(bad[:5]) or "all in place"))
sys.exit(1 if bad else 0)
PY
); lr=$?
if [ "$lr" = 0 ]; then echo "ok   the ledger's files: $lo"
else echo "FAIL the ledger's files: $lo"; fails=$((fails + 1)); fi
# the units (units/status.tsv, internal) give the hold lists, and RESULTS.md's counts and name lists follow them
# (lab/tools/units.py check, lab/tools/prose_counts.py --check; the reviewer, 2026-12-04)
    uo=$(git reset -q --hard "$base" && python3 -I lab/tools/units.py check 2>&1 && python3 -I lab/tools/prose_counts.py --check 2>&1); ur=$?
    if [ "$ur" = 0 ]; then echo "ok   the units and the prose counts are as units/status.tsv and the data give them"
    else echo "FAIL the units or the prose counts:"; sed 's/^/     /' <<<"$uo" | tail -n 5; fails=$((fails + 1)); fi
    # the lab's pre-flight gate (the reviewer, 2026-12-04) is lab-only: the exported tree has no gate, and its enqueue
    # scripts start without one (they stop later, at their own first missing setting, never at the gate)
    gp=$(cd "$T/out-pb" && ls lab/tools/preflight.py lab/tools/preflight-gate.sh lab/tools/fulltest.sh 2>/dev/null | head -3)
    gout=""
    for e in kinds/protobuf/bench/enqueue-pb.sh kinds/timers/bench/enqueue-cost.sh kinds/timers/bench/enqueue.sh lab/tools/rb-update-enqueue.sh; do
        [ -f "$T/out-pb/$e" ] || continue
        o=$(cd "$T/out-pb" && env -u C -u OK HOME="$T/gate-home" timeout 60 bash "$e" 2>&1); r=$?
        if [ "$r" = 3 ] || grep -q "preflight gate" <<<"$o"; then gout="$gout $e"; fi
    done
    if [ -z "$gp" ] && [ -z "$gout" ] && grep -q '\[ ! -f "\$G" \] ||' "$T/out-pb/lab/tools/rb-night.sh"; then
        echo "ok   the exported tree has no pre-flight gate, and its enqueue scripts start without one"
    else
        echo "FAIL the pre-flight gate in the exported tree: files ${gp:-none}, scripts stopped by it:${gout:- none}"; fails=$((fails + 1))
    fi
    if [ "$QUICK" != 1 ]; then
        libs_from=${VL_PROTOBUF_LIBS_FROM:-$HOME/vl-scratch/kind-protobuf-libs}
        mkdir -p "$T/pblibs"
        for d in "$libs_from"/*; do
            grep -qE "^$(basename "$d")[[:space:]]" "$T/r/kinds/protobuf/held/libs.lock" || cp -a "$d" "$T/pblibs/"
        done
        recs=$(cd "$T/out-pb" && ls records/protobuf/*/pb_*.json | grep -v -e '/pb_test.json$' -e '^records/protobuf/host/')
        out=$(cd "$T/out-pb" && VL_REPO="$T/out-pb" VL_TREE=1 VL_PROTOBUF_LIBS_FROM="$T/pblibs" \
              bash kinds/protobuf/bench/protoverify.sh $recs 2>&1); rc=$?
        n=$(grep -c ': MATCH ' <<<"$out"); want=$(wc -w <<<"$recs")
        if [ "$rc" = 0 ] && [ "$n" = "$want" ]; then
            echo "ok   the shown Protocol Buffers records rebuild from the exported tree alone: $n of $want MATCH"
        else
            echo "FAIL the shown Protocol Buffers records from the exported tree: $n of $want MATCH, rc $rc"
            grep -v ': MATCH ' <<<"$out" | head -n 12 | sed 's/^/     /'; fails=$((fails + 1))
        fi
        # a record of a campaign in parts (the SAM D20's, 2026-12-01/02: run.sh LIBS_BUNDLE, the part's libraries
        # alone in the bundle, at places of their own) rebuilds from the exported tree as a reader would do it
        # (verify-build.sh passes the part's settings from the record)
        prec=$(cd "$T/out-pb" && ls records/stress/*/samd20-rb-stress-single-*.json 2>/dev/null \
               | while read -r f; do [ "$(jq -r '.per_lib.bundle_of_libs // false' "$f")" = true ] && echo "$f"; done | head -n 1)
        if [ -z "$prec" ]; then
            echo "FAIL no SAM D20 record of a campaign in parts in the export"; fails=$((fails + 1))
        else
            out=$(cd "$T/out-pb" && VL_REPO="$T/out-pb" VL_TREE=1 timeout 1800 bash lab/tools/verify-build.sh "$prec" 2>&1); rc=$?
            if [ "$rc" = 0 ] && grep -q ': MATCH ' <<<"$out"; then
                echo "ok   a SAM D20 record of a campaign in parts ($(jq -r .per_lib.part "$T/out-pb/$prec")) rebuilds from the exported tree: MATCH"
            else
                echo "FAIL a SAM D20 record of a campaign in parts from the exported tree ($prec): rc $rc"
                head -n 12 <<<"$out" | sed 's/^/     /'; fails=$((fails + 1))
            fi
        fi
        # a two-core record (the Pico 2's pxq CrossCore, per_lib.xcore: library 41 in its own image, built by the
        # two-core copy run_xcore.sh) rebuilds from the exported tree as a reader would do it; until 2026-12-06
        # verify-build.sh called run.sh for it, which stops at "LIBS: 41 is not a library index" (exit 3)
        xrec=$(cd "$T/out-pb" && ls records/stress/*/rp2350-rb-stress-single-*.json 2>/dev/null \
               | while read -r f; do [ "$(jq -r '.per_lib.xcore // false' "$f")" = true ] && echo "$f"; done | head -n 1)
        if [ -z "$xrec" ]; then
            echo "FAIL no two-core record of the Pico 2 in the export"; fails=$((fails + 1))
        else
            out=$(cd "$T/out-pb" && VL_REPO="$T/out-pb" VL_TREE=1 timeout 1800 bash lab/tools/verify-build.sh "$xrec" 2>&1); rc=$?
            if [ "$rc" = 0 ] && grep -q ': MATCH ' <<<"$out"; then
                echo "ok   a two-core record of the Pico 2 (per_lib.xcore, run_xcore.sh) rebuilds from the exported tree: MATCH"
            else
                echo "FAIL a two-core record of the Pico 2 from the exported tree ($xrec): rc $rc"
                head -n 12 <<<"$out" | sed 's/^/     /'; fails=$((fails + 1))
            fi
        fi
    fi
else
    echo "FAIL the export of the tree was refused (held configurations case)"; fails=$((fails + 1))
fi
#@end
if [ -s "$T/led-counts" ]; then
    echo "     ledger cache ($([ "$FAST" = 1 ] && echo "kept across runs, $LCACHE" || echo "this run's own")): $(awk '/from the cache/ {a += $1} /to rebuild/ {b += $1} END {print a + 0 " entries taken from it, " b + 0 " rebuilt"}' "$T/led-counts")"
fi
if [ "$FAST" = 1 ] && [ "${VL_FAST_PROOF:-0}" = 1 ]; then
    if [ -s "$T/proof-diff" ]; then
        echo "FAIL the proof: of $(wc -l < "$T/proof-n") checks, these differ with the cache and without it:"; sed 's/^/     /' "$T/proof-diff"
        fails=$((fails + 1))
    else
        echo "ok   the proof: $(wc -l < "$T/proof-n" 2>/dev/null || echo 0) checks, each the same with the cache and without it (output and exit code)"
    fi
fi
[ "$FAST" = 1 ] && [ -f "$T/export-cache/runs.log" ] && echo "     export cache: $(awk '{t += $4; m += $(NF-3); r += $(NF-1)} END {print NR " checks, " t + 0 " findings taken, " m + 0 " made, " r + 0 " refused"}' "$T/export-cache/runs.log")"
[ "$fails" = 0 ] && echo "every case as expected" || echo "$fails cases not as expected"
[ "$fails" = 0 ]
