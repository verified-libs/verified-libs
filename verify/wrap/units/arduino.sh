# The wrap check's build of arduino (sourced by run.sh's build script in the toolchain image, in /b,
# with CC, CXX, H (the hostified benchmark tree) and L (its libraries) set; objects to o/).
ARD="-I$H/shims/arduino -I$L/arduino-api -I$L/arduino-renesas/cores/arduino"
$CXX $ARD -c $H/adapters_wave2/adapter_arduino_rb.cpp -o o/adapter_arduino_plain.o
$CXX $ARD -DARDUINO_SAFE=1 -c $H/adapters_wave2/adapter_arduino_rb.cpp -o o/adapter_arduino_safe.o
$CXX $ARD -c /v/wrap/adapters/arduino_grid.cpp -o o/arduino_grid.o
