/* wolfCrypt's user settings for the cryptographic-primitives kind (settings.h:25 "add/edit user_settings.h, and
 * compile with -DWOLFSSL_USER_SETTINGS"; after examples/configs/user_settings_baremetal.h at v5.9.6-stable): wolfCrypt
 * alone (no TLS), no OS, no file system, no heap, SHA-256 and nothing else that SHA-256 does not need. The SHA-256
 * options themselves (USE_SLOW_SHA256, SHA256_MANY_REGISTERS, WOLFSSL_SHA256_ALT_CH_MAJ, WOLFSSL_ARMASM and
 * WOLFSSL_ARMASM_THUMB2) are each configuration's defines (build.txt), as wolfcrypt/src/sha256.c:47-56 names them. */
#ifndef VL_WOLFSSL_USER_SETTINGS_H
#define VL_WOLFSSL_USER_SETTINGS_H
#define WOLFCRYPT_ONLY
#define SINGLE_THREADED
#define NO_FILESYSTEM
#define NO_WRITEV
#define WOLFSSL_NO_SOCK
#define WOLFSSL_IGNORE_FILE_WARN
#define WOLFSSL_GENERAL_ALIGNMENT 4
#define SIZEOF_LONG_LONG 8
#define WOLFSSL_NO_MALLOC
#define NO_WOLFSSL_MEMORY
#define NO_ERROR_STRINGS
#define WC_NO_RNG
#define WC_NO_HASHDRBG
#define NO_RSA
#define NO_DH
#define NO_DSA
#define NO_AES
#define NO_DES3
#define NO_RC4
#define NO_MD4
#define NO_MD5
#define NO_SHA
#define WOLFSSL_NO_SHA512
#define NO_HMAC
#define NO_ASN
#define NO_CODING
#define NO_PWDBASED
#define NO_SIG_WRAPPER
#define NO_OLD_RNGNAME
#endif
