#!/bin/bash
# Step 4 of the plan: every configuration (and the reference) compiled for the
# four cores of the six boards at -Os and -O2, with the compiler flags of the
# version 2 benchmark (firmware/nrf5340-rb-bench/Makefile, COMMONF; the
# soft-float ABI of every board's board.mk), each linked into an ELF of its
# own that calls only its one-shot call (cross_main.c, CRC_ONESHOT_ONLY).
# Runs inside the toolchain image (make cross). Output: build/x/<core>/<opt>/
# <config>.elf and .map, and build/x/sizes.tsv (sizes.py). Never run on a board.
set -euo pipefail
cd "$(dirname "$0")"
LIBS=${LIBS:-/libs}
GEN=build/gen/src
CONFIGS="ref32 ref16 ref8"   # and each library's, by its own lines
INC="-I."
OWN_C="ref_crc.c"
OWN_CXX=""
LIB_C=""
LIB_CXX=""
CONFIGS="$CONFIGS etl_crc32_t256 etl_crc32_t16 etl_crc16_t256 etl_crc16_t16 etl_crc8_t256 etl_crc8_t16"; INC="$INC -I$LIBS/etl/include"; OWN_CXX="$OWN_CXX adapter_etl.cpp"
CONFIGS="$CONFIGS zlib_crc32"; INC="$INC -I$LIBS/zlib"; OWN_C="$OWN_C adapter_zlib.c"; LIB_C="$LIB_C $LIBS/zlib/crc32.c"
CONFIGS="$CONFIGS libcrc_crc32 libcrc_ccitt_ffff"; INC="$INC -I$LIBS/libcrc/include"; OWN_C="$OWN_C adapter_libcrc.c"; LIB_C="$LIB_C $LIBS/libcrc/src/crc32.c $LIBS/libcrc/src/crcccitt.c"
CONFIGS="$CONFIGS acecrc_crc8_byte"; INC="$INC -Ishims/acecrc -I$LIBS/acecrc/src"; OWN_CXX="$OWN_CXX adapter_acecrc.cpp"
LIB_CXX="$LIB_CXX $LIBS/acecrc/src/ace_crc/crc8_byte.cpp"
CONFIGS="$CONFIGS crcpp_ccittfalse_table"; INC="$INC -I$LIBS/crcpp/inc"; OWN_CXX="$OWN_CXX adapter_crcpp.cpp"
CONFIGS="$CONFIGS crcany_crc32_byte crcany_crc32_word crcany_crc32_bit crcany_crc16_byte crcany_crc8_byte"; INC="$INC -I$GEN"; OWN_C="$OWN_C adapter_crcany.c"; LIB_C="$LIB_C $GEN/crc32iso_hdlc.c $GEN/crc16ibm_3740.c $GEN/crc8smbus.c"
CONFIGS="$CONFIGS rust_crc32_table1"; OWN_C="$OWN_C adapter_rust.c"
CONFIGS="$CONFIGS crac_crc32_lut256 crac_crc32_lut32 crac_crc32_lut16 crac_crc16_lut256 crac_crc16_lut32 crac_crc16_lut16 crac_crc8_lut256 crac_crc8_lut32 crac_crc8_lut16"   # CRaC (lib/crac)
INC="$INC -I$LIBS/crac/include"
OWN_CXX="$OWN_CXX adapter_crac.cpp"

for core in m0plus m4 m7 m33; do
    case $core in
        m0plus) cpu=cortex-m0plus; rt=thumbv6m-none-eabi ;;
        m4)     cpu=cortex-m4;     rt=thumbv7em-none-eabi ;;
        m7)     cpu=cortex-m7;     rt=thumbv7em-none-eabi ;;
        m33)    cpu=cortex-m33;    rt=thumbv8m.main-none-eabi ;;
    esac
    ARCH="-mcpu=$cpu -mthumb -mfloat-abi=soft"
    for opt in -Os -O2; do
        d=build/x/$core/${opt#-}
        mkdir -p "$d/o"
        COMMONF="$ARCH $opt -g -Wall -Wextra -Wno-unused-function -DNDEBUG -DCRC_ONESHOT_ONLY -ffreestanding -ffunction-sections -fdata-sections $INC"
        objs=""
        for f in $OWN_C $LIB_C; do
            o=$d/o/$(echo "$f" | tr '/' '_' | sed 's/^_*//').o
            arm-none-eabi-gcc $COMMONF -std=c11 -w -c "$f" -o "$o"
            objs="$objs $o"
        done
        for f in $OWN_CXX $LIB_CXX; do
            o=$d/o/$(echo "$f" | tr '/' '_' | sed 's/^_*//').o
            # without -ffreestanding, as the bench builds its C++ adapters
            # (firmware/nrf5340-rb-bench/Makefile: filter-out -ffreestanding)
            arm-none-eabi-g++ ${COMMONF/-ffreestanding/} -std=c++20 -fno-exceptions -fno-rtti -fno-threadsafe-statics -w -c "$f" -o "$o"
            objs="$objs $o"
        done
        # The Rust configuration: the crate for the core's soft-float target,
        # opt-level from the C build's (-Os -> s, -O2 -> 2), as common/rust.mk.
        ( cd rust && CARGO_PROFILE_RELEASE_OPT_LEVEL=${opt#-O} RUSTFLAGS="-C target-cpu=$cpu" \
            cargo build -q --offline --locked --release --target $rt --target-dir "$OLDPWD/$d/rust" )
        rlib=$d/rust/$rt/release/libvl_crc_rust.a
        LD="arm-none-eabi-g++ $ARCH $opt --specs=nano.specs --specs=nosys.specs -Wl,--gc-sections"
        arm-none-eabi-gcc $COMMONF -std=c11 -c cross_main.c -o "$d/o/main_none.o"
        $LD -Wl,-Map="$d/none.map" -o "$d/none.elf" "$d/o/main_none.o"
        for c in $CONFIGS; do
            arm-none-eabi-gcc $COMMONF -std=c11 -DONE="adapter_$c" -c cross_main.c -o "$d/o/main_$c.o"
            extra=""
            [ "$c" = rust_crc32_table1 ] && extra="$rlib"
            $LD -Wl,-Map="$d/$c.map" -o "$d/$c.elf" "$d/o/main_$c.o" $objs $extra
        done
        echo "built $core $opt"
    done
done
# The board's CRC unit (step 11; tools-v1.13): adapter_hw.c has no build of its own for a core, so it is built for each
# board of boards.txt with that board's support (firmware/common/<board>: board.h, its board.mk's ARCH), at -O2, as the
# board images build it, each linked as above against the empty program of the same build: build/x/board-<board>/O2/.
FW=../../firmware/common
for b in $(awk '!/^#/ && NF > 1 {for (i = 2; i <= NF; i++) print $i}' boards.txt | sort -u); do
    BARCH=$(sed -n 's/^ARCH *= *//p' "$FW/$b/board.mk")
    d=build/x/board-$b/O2
    mkdir -p "$d/o"
    # the include path of bench/onecrc.py's flags(): the bench directory (bench.h, which board.h includes), the board's
    # support, the common firmware, then the kind's and the libraries'
    BF="$BARCH -O2 -g -Wall -Wextra -Wno-missing-field-initializers -Wno-unused-function -DNDEBUG -DCRC_ONESHOT_ONLY -ffreestanding -ffunction-sections -fdata-sections -Ibench -I$FW/$b -I$FW $INC"
    BLD="arm-none-eabi-g++ $BARCH -O2 --specs=nano.specs --specs=nosys.specs -Wl,--gc-sections"
    arm-none-eabi-gcc $BF -std=c11 -w -c adapter_hw.c -o "$d/o/adapter_hw.o"
    arm-none-eabi-gcc $BF -std=c11 -c cross_main.c -o "$d/o/main_none.o"
    $BLD -Wl,-Map="$d/none.map" -o "$d/none.elf" "$d/o/main_none.o"
    for c in $(awk -v b="$b" '!/^#/ {for (i = 2; i <= NF; i++) if ($i == b) print $1}' boards.txt); do
        arm-none-eabi-gcc $BF -std=c11 -DONE="$c" -c cross_main.c -o "$d/o/main_$c.o"
        $BLD -Wl,-Map="$d/${c#adapter_}.map" -o "$d/${c#adapter_}.elf" "$d/o/main_$c.o" "$d/o/adapter_hw.o"
    done
    echo "built board $b"
done
python3 -I sizes.py build/x > build/x/sizes.tsv
echo "sizes: build/x/sizes.tsv"
