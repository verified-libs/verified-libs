000300	# micoring: generate the config header for its documented SPSC mode, from the
000310	# library's own source-tree header (the CMake option MRING_CONCURRENCY_MODE
000320	# does the same). Kept in build/, never in the repo.
000330	mkdir -p build/gen/micoring
000340	sed 's/^#define MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SINGLE_CONTEXT$/#define MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SPSC_ATOMIC/' \
000350	    build/libs/micoring/include/mring_config.h > build/gen/micoring/mring_config.h
000360	grep -q 'MRING_CONCURRENCY_MODE MRING_CONCURRENCY_SPSC_ATOMIC$' build/gen/micoring/mring_config.h \
000370	    || { echo "micoring: could not select SPSC mode" >&2; exit 1; }
000380	# mring.h includes "mring_config.h" from its own directory first, so put an
000390	# unchanged copy of mring.h next to the generated config.
000400	cp build/libs/micoring/include/mring.h build/gen/micoring/mring.h
