# The wrap check's build of polycratia-spscring (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
# polycratia uses try/catch: exceptions on (as in the benchmark's libs.mk)
PC="-I$L/polycratia-spscring/include -fexceptions"
$CXX $PC -c $H/adapters_wave2/adapter_polycratia.cpp -o o/adapter_polycratia.o
$CXX $PC -c /v/wrap/adapters/polycratia_grid.cpp -o o/polycratia_grid.o
