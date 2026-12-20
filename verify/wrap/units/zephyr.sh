# The wrap check's build of zephyr (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
ZR="-I$H/shims/zephyr -I$L/zephyr-ringbuf/include -Wno-deprecated-declarations"
$CC $ZR -c $H/adapters_wave2/adapter_zephyr.c -o o/adapter_zephyr.o
$CC $ZR -DZEPHYR_RB_SMP=1 -c $H/adapters_wave2/adapter_zephyr.c -o o/adapter_zephyr_smp.o
$CC $ZR -DZG_PFX=zg_ -DZG_SMP=0 -DZG_LARGE=0 -c /v/wrap/adapters/zephyr_grid.c -o o/zg.o
$CC $ZR -DZG_PFX=zgs_ -DZG_SMP=1 -DZG_LARGE=0 -c /v/wrap/adapters/zephyr_grid.c -o o/zgs.o
$CC $ZR -DZG_PFX=zgl_ -DZG_SMP=0 -DZG_LARGE=1 -c /v/wrap/adapters/zephyr_grid.c -o o/zgl.o
$CC $ZR -DZG_PFX=zgsl_ -DZG_SMP=1 -DZG_LARGE=1 -c /v/wrap/adapters/zephyr_grid.c -o o/zgsl.o
$CC $ZR -DZG_PFX=zgi_ -DZG_SMP=0 -DZG_LARGE=0 -DZG_ITEM=1 -c /v/wrap/adapters/zephyr_grid.c -o o/zgi.o
