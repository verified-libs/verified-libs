# The wrap check's build of lwrb (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
LW="-I$L/lwrb/lwrb/src/include -I$L/lwrb/lwrb/src"
$CC $LW -c $H/adapter_lwrb.c -o o/adapter_lwrb.o
$CC $LW -c $L/lwrb/lwrb/src/lwrb/lwrb.c -o o/lwrb.o
$CC $LW -c /v/wrap/adapters/lwrb_grid_at.c -o o/lwrb_grid_at.o
$CC $LW -c /v/wrap/adapters/lwrb_grid_na.c -o o/lwrb_grid_na.o
