# The wrap check's build of micoring (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
# micoring: the SPSC modes from the generated configs first on the include path (fetch-libs.sh: SPSC_ATOMIC in
# build/gen/micoring, the three further ones in directories below it), the single-context mode from the library's own
# (each grid file checks the mode it got). The benchmark adapter is built without its zero-copy calls here (run.sh's
# BENCH_NO_ALIGN, micoring_zc.inc): they work on a ring of their own, which the check, one model per adapter, can't
# follow; that interface has grids of its own, in all five modes
MA="-I$H/build/gen/micoring -I$L/micoring/include -I$L/micoring/src"
MS="-I$L/micoring/include -I$L/micoring/src"
$CC $MA -c $H/adapters_wave2/adapter_micoring.c -o o/adapter_micoring.o
$CC $MA -c $L/micoring/src/mring.c -o o/micoring_mring.o
$CC $MA -c /v/wrap/adapters/mico_grid_atomic.c -o o/mico_atomic.o
$CC $MS -c /v/wrap/adapters/mico_grid_single.c -o o/mico_single.o
$CC $MS -DMZ_PFX=mizs_ -DMZ_WANT=MRING_CONCURRENCY_SINGLE_CONTEXT -c /v/wrap/adapters/mico_zc_grid.c -o o/mico_zc_single.o
$CC $MA -DMZ_PFX=miza_ -DMZ_WANT=MRING_CONCURRENCY_SPSC_ATOMIC -c /v/wrap/adapters/mico_zc_grid.c -o o/mico_zc_atomic.o
for m in padded:mizp_:SPSC_PADDED shadow:mizh_:SPSC_SHADOW both:mizb_:SPSC_PADDED_SHADOW; do
    d=${m%%:*}; w=${m##*:}; p=${m#*:}; p=${p%%:*}
    MM="-I$H/build/gen/micoring/$d -I$L/micoring/include -I$L/micoring/src"
    $CC $MM -c /v/wrap/adapters/mico_grid_$d.c -o o/mico_$d.o
    $CC $MM -DMZ_PFX=$p -DMZ_WANT=MRING_CONCURRENCY_$w -c /v/wrap/adapters/mico_zc_grid.c -o o/mico_zc_$d.o
done
