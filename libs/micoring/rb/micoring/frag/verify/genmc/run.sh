000600	    mut micoring $k $LIBS/micoring/src/mring.c mring.c
001390	  # micoring: generated SPSC-mode config (fetch-libs.sh) next to mring.h.
001400	  lib 'micoring $(pin micoring) (SPSC mode)'    MICORING   spsc_c.c     -Ifirmware/nrf5340-rb-bench/build/gen/micoring -I$LIBS/micoring/src
001670	  MR=\"-Ifirmware/nrf5340-rb-bench/build/gen/micoring -I$LIBS/micoring/src\"
001750	  blk 'micoring push_many/pop_many'        MICORING_MANY  block_c.c   micoring   yes '' \$MR
001760	  blk 'micoring peek + pop(NULL)'          MICORING_PEEK  block_c.c   micoring   no  '' \$MR
