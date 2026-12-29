# The wrap check's build of qp-lfrb (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
QS=$L/qp-lfrb/src
$CC -I$QS -c $H/adapters_wave2/adapter_qp_lfrb.c -o o/adapter_qp_lfrb.o
$CC -I$QS -c $QS/ring_buf.c -o o/qp_ring_buf.o
$CC -I$QS -c $QS/ring_buf_block.c -o o/qp_ring_buf_block.o
# the variants: the two typedef lines of ring_buf.h edited, as a user does (checked below)
qpv() {
  d=qpv/$1; mkdir -p $d; cp $QS/ring_buf.c $QS/ring_buf_block.c $d/
  sed -e "s/^typedef uint16_t RingBufCtr;/typedef $2 RingBufCtr;/" -e "s/^typedef uint8_t RingBufElement;/typedef $3 RingBufElement;/" $QS/ring_buf.h > $d/ring_buf.h
  grep -q "^typedef $2 RingBufCtr;" $d/ring_buf.h && grep -q "^typedef $3 RingBufElement;" $d/ring_buf.h || { echo "qp variant $1: typedef edit failed"; exit 2; }
  $CC -I$d -DQP_PFX=$1_ "-DQP_NAME=\"RingBufCtr $2, RingBufElement $3\"" "-DQP_SIZES=$4" -c /v/wrap/adapters/qp_grid.c -o o/qp_$1.o
}
qpv qp8 uint8_t uint8_t 'QP_ROW(1, 2) QP_ROW(2, 128) QP_ROW(3, 255)'
qpv qp16 uint16_t uint8_t 'QP_ROW(1, 2) QP_ROW(2, 128) QP_ROW(3, 65535)'
qpv qp32 uint32_t uint8_t 'QP_ROW(1, 2) QP_ROW(2, 128) QP_ROW(3, 100000)'
qpv qp16e32 uint16_t uint32_t 'QP_ROW(1, 2) QP_ROW(2, 128)'
