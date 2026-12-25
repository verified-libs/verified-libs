# The wrap check's build of wizard97-ringbuf (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
W97="-I$L/wizard97-ringbuf"
$CXX $W97 -c $H/adapters_wave2/adapter_wizard97_plain.cpp -o o/adapter_w97p.o
$CXX $W97 -c $H/adapters_wave2/adapter_wizard97_primask.cpp -o o/adapter_w97m.o
$CXX $W97 -DW97_LOCKED=0 -c /v/wrap/adapters/wizard97_grid.cpp -o o/w97_plain.o
$CXX $W97 -DW97_LOCKED=1 -c /v/wrap/adapters/wizard97_grid.cpp -o o/w97_locked.o
