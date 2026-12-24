# The wrap check's build of embeddedartistry (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
EA="-I$L/embeddedartistry/examples/c/circular_buffer"
$CC $EA -c $H/adapters_wave2/adapter_ea_cbuf.c -o o/adapter_ea.o
$CC $EA -c $L/embeddedartistry/examples/c/circular_buffer/circular_buffer_no_modulo_threadsafe.c -o o/ea_ts.o
for v in mod nomod ts; do $CC $EA -c /v/wrap/adapters/ea_grid_$v.c -o o/ea_grid_$v.o; done
