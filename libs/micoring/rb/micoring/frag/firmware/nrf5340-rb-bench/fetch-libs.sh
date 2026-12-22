000300	# micoring: generate the config header for its documented SPSC mode, from the
000310	# library's own source-tree header (the CMake option MRING_CONCURRENCY_MODE
000320	# does the same). Kept in build/, never in the repo.
000330	mkdir -p build/gen/micoring
000340	sed 's/^#define MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SINGLE_CONTEXT$/#define MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SPSC_ATOMIC/' \
000350	    build/libs/micoring/include/mring_config.h > build/gen/micoring/mring_config.h
000360	grep -q 'MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SPSC_ATOMIC$' build/gen/micoring/mring_config.h \
000370	    || { echo "micoring: could not select SPSC mode" >&2; exit 1; }
000380	# an unchanged copy of mring.h beside it: the GenMC runs take both from here
000400	cp build/libs/micoring/include/mring.h build/gen/micoring/mring.h
000401	# its three further SPSC modes (v1.0.1), the same way, a directory each
000402	for m in PADDED:padded SHADOW:shadow PADDED_SHADOW:both; do
000403	    mkdir -p "build/gen/micoring/${m#*:}"
000404	    sed "s/^#define MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SINGLE_CONTEXT\$/#define MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SPSC_${m%%:*}/" \
000405	        build/libs/micoring/include/mring_config.h > "build/gen/micoring/${m#*:}/mring_config.h"
000406	    grep -q "MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SPSC_${m%%:*}\$" "build/gen/micoring/${m#*:}/mring_config.h" \
000407	        || { echo "micoring: could not select the ${m#*:} mode" >&2; exit 1; }
000408	    cp build/libs/micoring/include/mring.h "build/gen/micoring/${m#*:}/mring.h"
000409	done
