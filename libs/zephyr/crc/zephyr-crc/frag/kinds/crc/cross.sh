000250-zephyr-crc-01	CONFIGS="$CONFIGS zephyr_crc32_ieee zephyr_crc16_itu_t zephyr_crc8_ccitt"
000250-zephyr-crc-02	OWN_C="$OWN_C adapter_zephyr.c"
000250-zephyr-crc-03	LIB_C="$LIB_C $LIBS/zephyr/subsys/crc/crc32_sw.c $LIBS/zephyr/subsys/crc/crc16_sw.c $LIBS/zephyr/subsys/crc/crc8_sw.c"
