# The wrap check's build of diffstorm-cb (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
DS="-I$L/diffstorm-cb/src"
$CC $DS -c $H/adapters_wave2/adapter_diffstorm.c -o o/adapter_diffstorm.o
$CC $DS -c $L/diffstorm-cb/src/cb.c -o o/diffstorm_cb.o
$CC $DS -c /v/wrap/adapters/ds_grid_u8.c -o o/ds_grid_u8.o
$CC $DS -c /v/wrap/adapters/ds_grid_u32.c -o o/ds_grid_u32.o
$CC $DS -std=c99 -D_POSIX_C_SOURCE=200809L -c /v/wrap/adapters/ds_grid_c99.c -o o/ds_grid_c99.o
