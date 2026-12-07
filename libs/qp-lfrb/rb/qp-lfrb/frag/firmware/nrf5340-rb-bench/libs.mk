000140	WAVE2_OBJS += build/w2_qp_lfrb.o build/qp_ring_buf.o
000400	QP_I  = -I$(L)/qp-lfrb/src
000410	build/w2_qp_lfrb.o: $(W2)/adapter_qp_lfrb.c | build
000420		$(CC_LIB) $(CFLAGS) $(QP_I) -c $< -o $@
000430	build/qp_ring_buf.o: $(L)/qp-lfrb/src/ring_buf.c | build
000440		$(CC_LIB) $(CFLAGS) $(QP_I) -c $< -o $@
