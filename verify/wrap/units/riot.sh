# The wrap check's build of riot (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
RIOT="-I$H/shims/riot -I$L/riot/sys/include"
$CC $RIOT -c $H/adapters_wave2/adapter_riot_tsrb.c -o o/adapter_riot.o
$CC $RIOT -c $L/riot/sys/tsrb/tsrb.c -o o/tsrb.o
$CC $RIOT -c /v/wrap/adapters/riot_grid.c -o o/riot_grid.o
