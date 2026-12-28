000228	CONFIGS="$CONFIGS libcrc_crc32 libcrc_ccitt_ffff"; INC="$INC -I$LIBS/libcrc/include"; OWN_C="$OWN_C adapter_libcrc.c"; LIB_C="$LIB_C $LIBS/libcrc/src/crc32.c $LIBS/libcrc/src/crcccitt.c"
