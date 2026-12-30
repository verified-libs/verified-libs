/* wolfCrypt's user settings for AES-CCM: SHA-256's (../wolfssl-settings/user_settings.h) with AES and AES-CCM turned on,
 * SHA-256 and AES-GCM off. Everything else of AES stays as the library has it. */
#ifndef VL_WOLFSSL_USER_SETTINGS_CCM_H
#define VL_WOLFSSL_USER_SETTINGS_CCM_H
#include "../wolfssl-settings/user_settings.h"
#undef NO_AES
#define HAVE_AESCCM
#define NO_SHA256
#endif
