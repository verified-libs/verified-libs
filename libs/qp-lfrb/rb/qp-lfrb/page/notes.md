<!-- vl-note 000090 N11 -->
- **[N11]** QuantumLeaps LFRB: block transfers use `RingBuf_put_block` and
  `RingBuf_get_block`, which are in a file of their own (`ring_buf_block.c`);
  the flash size includes it.
