000580	    mut qp $k $LIBS/qp-lfrb/src/ring_buf.c ring_buf.c
000590	    cp ../../$LIBS/qp-lfrb/src/ring_buf.h $M/qp-$k/
001380	  lib 'QuantumLeaps LFRB $(pin qp-lfrb)'       QP         spsc_c.c     -I$LIBS/qp-lfrb/src
