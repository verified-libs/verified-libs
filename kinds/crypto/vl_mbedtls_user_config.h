/* Mbed TLS's user configuration for the cryptographic-primitives kind (MBEDTLS_USER_CONFIG_FILE, included after
 * include/mbedtls/mbedtls_config.h, as mbedtls_config.h:3973-3987 documents it): the default configuration as shipped,
 * with the two options a board without an OS clock cannot have, as their own words say: MBEDTLS_HAVE_TIME "Comment if
 * your system does not support time functions" (mbedtls_config.h:125) and MBEDTLS_HAVE_TIME_DATE "Comment if your
 * system does not have a correct clock" (142). Nothing of SHA-256 depends on them; library/platform_util.c (for
 * mbedtls_platform_zeroize) does not build without a clock otherwise. Both configurations use it. */
#undef MBEDTLS_HAVE_TIME
#undef MBEDTLS_HAVE_TIME_DATE
