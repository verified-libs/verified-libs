000600	    mut micoring $k $LIBS/micoring/src/mring.c mring.c
000600-micoring-01	    mut micoring_zc $k $LIBS/micoring/src/mring_zc.c mring_zc.c
001390	  # micoring: generated SPSC-mode config (fetch-libs.sh) next to mring.h.
001400	  lib 'micoring $(pin micoring) (SPSC mode)'    MICORING   spsc_c.c     -Ifirmware/nrf5340-rb-bench/build/gen/micoring -I$LIBS/micoring/src
001400-micoring-01	  lib 'micoring $(pin micoring) (SPSC padded mode)' MICORING spsc_c.c -Ifirmware/nrf5340-rb-bench/build/gen/micoring/padded -I$LIBS/micoring/src
001400-micoring-02	  lib 'micoring $(pin micoring) (SPSC shadow mode)' MICORING spsc_c.c -Ifirmware/nrf5340-rb-bench/build/gen/micoring/shadow -I$LIBS/micoring/src
001400-micoring-03	  lib 'micoring $(pin micoring) (SPSC padded + shadow mode)' MICORING spsc_c.c -Ifirmware/nrf5340-rb-bench/build/gen/micoring/both -I$LIBS/micoring/src
001670	  MR=\"-Ifirmware/nrf5340-rb-bench/build/gen/micoring -I$LIBS/micoring/src\"
001670-micoring-01	  MZI=-I$LIBS/micoring/include   # mring_zc.h
001750	  blk 'micoring push_many/pop_many'        MICORING_MANY  block_c.c   micoring   yes '' \$MR
001760	  blk 'micoring peek + pop(NULL)'          MICORING_PEEK  block_c.c   micoring   no  '' \$MR
001760-micoring-01	  blk 'micoring push_many/pop_many, padded mode' MICORING_MANY block_c.c micoring yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/padded -I$LIBS/micoring/src
001760-micoring-02	  blk 'micoring peek + pop(NULL), padded mode' MICORING_PEEK block_c.c micoring no '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/padded -I$LIBS/micoring/src
001760-micoring-03	  blk 'micoring push_many/pop_many, shadow mode' MICORING_MANY block_c.c micoring yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/shadow -I$LIBS/micoring/src
001760-micoring-04	  blk 'micoring peek + pop(NULL), shadow mode' MICORING_PEEK block_c.c micoring no '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/shadow -I$LIBS/micoring/src
001760-micoring-05	  blk 'micoring push_many/pop_many, padded + shadow mode' MICORING_MANY block_c.c micoring yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/both -I$LIBS/micoring/src
001760-micoring-06	  blk 'micoring peek + pop(NULL), padded + shadow mode' MICORING_PEEK block_c.c micoring no '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/both -I$LIBS/micoring/src
001760-micoring-07	  blk 'micoring zero-copy, SPSC mode' MICORING_ZC block_c.c micoring_zc yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring \$MZI -I$LIBS/micoring/src
001760-micoring-08	  blk 'micoring zero-copy, padded mode' MICORING_ZC block_c.c micoring_zc yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/padded \$MZI -I$LIBS/micoring/src
001760-micoring-09	  blk 'micoring zero-copy, shadow mode' MICORING_ZC block_c.c micoring_zc yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/shadow \$MZI -I$LIBS/micoring/src
001760-micoring-10	  blk 'micoring zero-copy, padded + shadow mode' MICORING_ZC block_c.c micoring_zc yes '' -Ifirmware/nrf5340-rb-bench/build/gen/micoring/both \$MZI -I$LIBS/micoring/src
