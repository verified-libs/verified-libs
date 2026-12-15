# The wrap check's build of micoring (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
# micoring: the SPSC_ATOMIC mode from the generated config first on the include path, the single-context
# mode from the library's own (each grid file checks the mode it got)
MA="-I$H/build/gen/micoring -I$L/micoring/include -I$L/micoring/src"
MS="-I$L/micoring/include -I$L/micoring/src"
$CC $MA -c $H/adapters_wave2/adapter_micoring.c -o o/adapter_micoring.o
$CC $MA -c $L/micoring/src/mring.c -o o/micoring_mring.o
$CC $MA -c /v/wrap/adapters/mico_grid_atomic.c -o o/mico_atomic.o
$CC $MS -c /v/wrap/adapters/mico_grid_single.c -o o/mico_single.o
