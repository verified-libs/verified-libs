000240-crac-01	CONFIGS="$CONFIGS crac_crc32_lut256 crac_crc32_lut32 crac_crc32_lut16 crac_crc16_lut256 crac_crc16_lut32 crac_crc16_lut16 crac_crc8_lut256 crac_crc8_lut32 crac_crc8_lut16"   # CRaC (lib/crac)
000240-crac-02	INC="$INC -I$LIBS/crac/include"
000240-crac-03	OWN_CXX="$OWN_CXX adapter_crac.cpp"
