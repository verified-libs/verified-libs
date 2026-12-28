/* wolfCrypt's user settings for the AES primitives of the cryptographic-primitives kind: SHA-256's
 * (../wolfssl-settings/user_settings.h) with AES and AES-GCM turned on and SHA-256 off. Everything else of AES stays as
 * the library has it; each configuration's options are its defines (build.txt), as wolfcrypt/src/aes.c:101-180 names them. */
#ifndef VL_WOLFSSL_USER_SETTINGS_AES_H
#define VL_WOLFSSL_USER_SETTINGS_AES_H
#include "../wolfssl-settings/user_settings.h"
#undef NO_AES
#define HAVE_AESGCM
#define NO_SHA256
#endif
