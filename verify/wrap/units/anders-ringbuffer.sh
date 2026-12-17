# The wrap check's build of anders-ringbuffer (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
AK="-I$L/anders-ringbuffer"
$CC $AK -c $H/adapter_anders.c -o o/adapter_anders.o
$CC $AK -c $L/anders-ringbuffer/ringbuffer.c -o o/anders_ringbuffer.o
$CC $AK -c /v/wrap/adapters/anders_grid.c -o o/anders_grid.o
