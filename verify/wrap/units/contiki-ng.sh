# The wrap check's build of contiki-ng (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
CK="-I$H/shims/contiki -I$L/contiki-ng/os"
$CC $CK -c $H/adapters_wave2/adapter_contiki.c -o o/adapter_contiki.o
$CC $CK -c $L/contiki-ng/os/lib/ringbuf.c -o o/ringbuf.o
$CC $CK -c /v/wrap/adapters/contiki_grid.c -o o/contiki_grid.o
