#!/bin/sh
# The fuzzing of step A (lab/plans/2026-11-29-protobuf-kind.md, sections 4 and 11), inside the toolchain image
# verified-libs/toolchain:2026-11-29, offline: libFuzzer on each library's decode of each message it claims (host/fuzz.c),
# seeds from host/cases.py --seeds, a fixed budget per target (SECONDS, default 1200), the corpus kept.
# Mounts: /k this directory (kinds/protobuf, read-only), /libs the libraries, /d the work directory with gen/ (the
# reference's generated code), the generated code of each library (as the host tests have it: g_nanopb, micropb_cpp3/1,
# and a held library's as ../held/fuzz.sh names it) and seeds/. Output in /d/fuzz/ (a run's part in FUZZ_RUN if set): bin/, corpus/<lib>-<msg>/, crash/<lib>-<msg>/,
# log/<lib>-<msg>.log and summary.tsv (lib, msg, exit, execs, corpus files, crash files).
# The C and C++ side with clang 21 (libFuzzer and its sanitizers), as the plan says.
# A held library's parts (lab/plans/2026-11-29-protobuf-kind.md, section 12) are in ../held/fuzz.sh, read here when it
# is there: HELD_LIBS, held_msgs and held_build.
# Usage: sh host/fuzz.sh [build|run|all] [LIB...]    (LIB: one of SHOWN or HELD_LIBS)
set -u
HELD_LIBS=""
[ -f /k/held/fuzz.sh ] && . /k/held/fuzz.sh
MODE=${1:-all}; [ $# -gt 0 ] && shift
SHOWN=   # the libraries of this tree, each by its own line
SHOWN="$SHOWN nanopb"
SHOWN="$SHOWN micropb_cpp"
SHOWN="$SHOWN pbview"
SHOWN="$SHOWN roo_pb"
LIBS=${*:-$SHOWN $HELD_LIBS}
SECONDS_PER=${SECONDS_PER:-1200}
D=/d; F=$D/fuzz; L=/libs
R=${FUZZ_RUN:-$F}   # where a run's corpus, crashes, logs and summary go (FUZZ_RUN: a smoke apart)
mkdir -p $F/bin $F/obj $R/corpus $R/crash $R/log
SAN="-O1 -g -fsanitize=fuzzer,address,undefined -fno-sanitize-recover=undefined"
OBJ="-O1 -g -fsanitize=fuzzer-no-link,address,undefined -fno-sanitize-recover=undefined"
NAMES="reading config nested choice table reading2 config2"
msgs() {   # the messages a library claims (codec.h bits, as its pb_codec says)
    case " $HELD_LIBS " in *" $1 "*) held_msgs $1; return ;; esac
    case $1 in nanopb|roo_pb) echo "0 1 2 3 4 5 6" ;; *) echo "0 1 2 3 4" ;; esac
}
codec() { case $1 in micropb_cpp) echo pb_micropb_cpp ;; *) echo pb_$1 ;; esac; }
build_lib() {   # lib -> the objects of the library and its adapter, in $F/obj/<lib>/
    o=$F/obj/$1; mkdir -p $o
    clang -std=c11 $OBJ -I/k -c /k/values.c -o $o/values.o || return 1
    case $1 in
    nanopb)
        G=$D/g_nanopb; I="-I/k -I$G -I$L/nanopb"
        for s in $G/vl.pb.c $G/vl_table.pb.c $G/vl2.pb.c $L/nanopb/pb_common.c $L/nanopb/pb_decode.c $L/nanopb/pb_encode.c /k/adapter_nanopb.c; do
            clang -std=c11 $OBJ $I -c $s -o $o/$(basename $s .c).o || return 1; done ;;
    micropb_cpp)
        clang++ -std=c++23 $OBJ -fno-exceptions -fno-rtti -I/k -I$D/micropb_cpp3/1 -I$L/micropb_cpp/src -c /k/adapter_micropb_cpp.cpp -o $o/adapter.o || return 1 ;;
    pbview)
        rust_lib $1 0x1fu /k/rust || return 1 ;;
    roo_pb)
        G=$D/g_roo/out; I="-I/k -I$G -I$L/roo_pb/src -I$L/roo_io/src -I$L/roo_logging/src -I$L/roo_backport/src -I$L/roo_time/src -I$L/roo_threads/src -I$L/roo_flags/src"
        clang++ -std=c++17 $OBJ -fno-exceptions -fno-rtti $I -c /k/adapter_roo_pb.cpp -o $o/adapter.o || return 1
        clang++ -std=c++17 $OBJ -fno-exceptions -fno-rtti $I -c $L/roo_pb/src/roo_pb/wire.cpp -o $o/wire.o || return 1
        clang++ -std=c++17 $OBJ -fno-exceptions -fno-rtti $I -c $L/roo_io/src/roo_io/text/unicode.cpp -o $o/unicode.o || return 1 ;;
    *)
        held_build $1 || return 1 ;;
    esac
}
rust_lib() {   # crate supported workspace: the crate with libFuzzer's coverage on stable Rust (sancov passes), into a
               # target directory of its own, and adapter_rust.c for it
        sup=$2
        ( cd $3 && CARGO_TARGET_DIR=$F/rtarget CARGO_HOME=$D/cargo-home RUSTFLAGS="-Cpasses=sancov-module -Cllvm-args=-sanitizer-coverage-level=3 -Cllvm-args=-sanitizer-coverage-inline-8bit-counters -Cllvm-args=-sanitizer-coverage-pc-table -Cllvm-args=-sanitizer-coverage-trace-compares" \
            cargo build -q -j4 --release --locked --offline --target x86_64-unknown-linux-gnu -p vl_$1 --features vl_$1/host ) || return 1
        # (--target: RUSTFLAGS then reach the crate and its dependencies only, not the build scripts)
        cp $F/rtarget/x86_64-unknown-linux-gnu/release/libvl_$1.a $o/ || return 1
        clang -std=c11 $OBJ -I/k -DRUST_LIB=$1 "-DRUST_NAME=\"$1\"" -DRUST_SUPPORTED=$sup -c /k/adapter_rust.c -o $o/adapter_rust.o || return 1
}
link_target() {   # lib msg
    o=$F/obj/$1
    clang -std=c11 $OBJ -I/k -DCODEC=$(codec $1) -DMSG=$2 -c /k/host/fuzz.c -o $o/fuzz_$2.o || return 1
    clang++ $SAN $o/fuzz_$2.o $(ls $o/*.o | grep -v '/fuzz_') $(ls $o/*.a 2>/dev/null) -lpthread -ldl -lm -o $F/bin/$1-$2 || return 1
}
if [ "$MODE" = build ] || [ "$MODE" = all ]; then
    for lib in $LIBS; do
        build_lib $lib || { echo "BUILD FAILED $lib"; continue; }
        for m in $(msgs $lib); do link_target $lib $m || echo "LINK FAILED $lib $m"; done
        echo "built $lib"
    done
fi
if [ "$MODE" = run ] || [ "$MODE" = all ]; then
    for lib in $LIBS; do
        for m in $(msgs $lib); do
            n=$(echo $NAMES | cut -d' ' -f$((m + 1))); t=$lib-$n
            [ -x $F/bin/$lib-$m ] || { printf '%s\t%s\tnot built\t\t\t\n' $lib $n >> $R/summary.tsv; continue; }
            mkdir -p $R/corpus/$t $R/crash/$t
            [ -d $D/seeds/$n ] && cp -n $D/seeds/$n/* $R/corpus/$t/ 2>/dev/null
            $F/bin/$lib-$m -max_total_time=$SECONDS_PER -rss_limit_mb=2048 -timeout=10 -print_final_stats=1 \
                -artifact_prefix=$R/crash/$t/ $R/corpus/$t > $R/log/$t.log 2>&1
            rc=$?
            ex=$(grep -o -E 'stat::number_of_executed_units: *[0-9]+' $R/log/$t.log | grep -o -E '[0-9]+$')
            printf '%s\t%s\t%s\t%s\t%s\t%s\n' $lib $n $rc "${ex:-?}" $(ls $R/corpus/$t | wc -l) $(ls $R/crash/$t | wc -l) >> $R/summary.tsv
            echo "$t: exit $rc, ${ex:-?} runs"
        done
    done
fi
