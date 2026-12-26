000580	    mut qp $k $LIBS/qp-lfrb/src/ring_buf.c ring_buf.c
000590	    cp ../../$LIBS/qp-lfrb/src/ring_buf.h $M/qp-$k/
000590-qp-lfrb-01	    mut qp_block $k $LIBS/qp-lfrb/src/ring_buf_block.c ring_buf_block.c
000590-qp-lfrb-02	    cp $M/qp-$k/ring_buf.c $M/qp-$k/ring_buf.h $M/qp_block-$k/
001380	  lib 'QuantumLeaps LFRB $(pin qp-lfrb)'       QP         spsc_c.c     -I$LIBS/qp-lfrb/src
001810-qp-lfrb-01	  QPI=-I$LIBS/qp-lfrb/src   # with single calls on one side a thread makes one call per byte: N=5, 6 calls
001810-qp-lfrb-02	  blk 'QuantumLeaps LFRB put_block/get_block' QP_BLOCK  block_c.c   qp_block   yes \"\$BIG\" \$QPI
001810-qp-lfrb-03	  check 'probe WRAP reachable: QuantumLeaps LFRB put_block' fail block_c.c \$BIG -DLIB_QP_BLOCK -DPROBE_WRAP \$QPI || ok=1
001810-qp-lfrb-04	  blk 'QuantumLeaps LFRB put_block, single get' QP_PUT_BLOCK block_c.c qp_block no '-DMAXCALLS=6' \$QPI
001810-qp-lfrb-05	  blk 'QuantumLeaps LFRB single put, get_block' QP_GET_BLOCK block_c.c qp_block no '-DMAXCALLS=6' \$QPI
