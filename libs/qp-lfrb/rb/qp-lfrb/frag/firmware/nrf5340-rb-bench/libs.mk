000140	WAVE2_OBJS += build/w2_qp_lfrb.o build/qp_ring_buf.o build/qp_ring_buf_block.o
000400	QP_I  = -I$(L)/qp-lfrb/src
000410	build/w2_qp_lfrb.o: $(W2)/adapter_qp_lfrb.c | build
000420		$(CC_LIB) $(CFLAGS) $(QP_I) -c $< -o $@
000430	build/qp_ring_buf.o: $(L)/qp-lfrb/src/ring_buf.c | build
000440		$(CC_LIB) $(CFLAGS) $(QP_I) -c $< -o $@
000440-qp-lfrb-01	build/qp_ring_buf_block.o: $(L)/qp-lfrb/src/ring_buf_block.c | build
000440-qp-lfrb-02		$(CC_LIB) $(CFLAGS) $(QP_I) -c $< -o $@
