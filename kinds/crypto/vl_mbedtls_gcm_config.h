/* Mbed TLS's configuration for AES-GCM alone in the cryptographic-primitives kind (MBEDTLS_CONFIG_FILE, instead of
 * include/mbedtls/mbedtls_config.h): the AES and the GCM module with every option of theirs as the library ships it. The
 * shipped configuration also has MBEDTLS_CIPHER_C, and then the GCM module takes its AES through the cipher layer, which
 * allocates a context on the heap at each key setup (library/cipher.c mbedtls_cipher_setup, cipher_wrap.c). Without it,
 * MBEDTLS_BLOCK_CIPHER_C is "auto-enabled" (include/mbedtls/config_adjust_legacy_crypto.h:366-375) and nothing is
 * allocated: "making it possible to save code size by disabling it in more circumstances. In particular, the CCM and GCM
 * modules no longer depend on MBEDTLS_CIPHER_C" (ChangeLog, 3.6.0). The choice of tables is each configuration's (build.txt). */
#ifndef VL_MBEDTLS_GCM_CONFIG_H
#define VL_MBEDTLS_GCM_CONFIG_H
#define MBEDTLS_HAVE_ASM
#define MBEDTLS_AES_C
#define MBEDTLS_GCM_C
#endif
