/* CRaC (pstolarz/CRaC, include/crac.h), pinned in libs.lock at v1.1 (2883217): a single C++17 header, any CRC as
 * crac::crc_algo<...>; our three CRCs are predefined: CRC32 (CRC-32/ISO-HDLC), CRC16_CCITT_FALSE (CRC-16/IBM-3740),
 * CRC8 (CRC-8/SMBUS) (crac.h:795-797, 850-852, 919-921), each checked against its check value at compile time
 * (check_val, crac.h:625-631). Nine configurations: the three CRCs, each with the three lookup tables the library
 * offers, set per type with crac::change_lut (crac.h:961-969; "LUT type may also be passed as the last argument to
 * crc_algo template shadowing the macro-define setting", README.md:35-38), so no CRAC_LUTxxx macro is set:
 *   LUT-256: one table of 256, one lookup per byte (crac.h:63-106);
 *   LUT-32: two tables of 16 (the low and the high nibble), two lookups per byte, XORed (crac.h:108-157);
 *   LUT-16: one table of 16, three lookups per byte (crac.h:159-211).
 * The tables are constexpr objects, built at compile time ("Lookup tables (LUT) generation ... at the compile
 * time", README.md:16-18; crac.h:435-436, 523-524): in flash, no init. One-shot: calc(in, len) (crac.h:674-680).
 * Streaming: a block_eng ("Calculation engine collects passed input blocks for processing CRC until final()",
 * crac.h:716-721); begin starts a fresh one (get_block_eng, crac.h:757-760), update calls update(), final returns
 * final(), which also resets the engine (crac.h:740-745). */
#include "adapters.h"
#include "crac.h"

#define CRAC_CFG(SYM, TITLE, ID, CLS, NOTE, ...)                                                                    \
    namespace SYM##_ns {                                                                                         \
    using A = __VA_ARGS__;                                                                                        \
    static uint32_t crc(uintptr_t a, uintptr_t b) { return (uint32_t)A::calc((const uint8_t *)a, (size_t)b); }  \
    static A::block_eng eng;                                                                                     \
    static uint32_t begin(uintptr_t, uintptr_t) { eng = A::get_block_eng(); return 0; }                         \
    static uint32_t update(uintptr_t a, uintptr_t b) { eng.update((const uint8_t *)a, (size_t)b); return 0; }    \
    static uint32_t final_(uintptr_t, uintptr_t) { return (uint32_t)eng.final(); }                              \
    }                                                                                                            \
    extern "C" const crc_adapter SYM = { TITLE, "crac", ID, CLS, 0, 0, NOTE, NULL, SYM##_ns::crc,                \
        CRC_STREAM(SYM##_ns::begin, SYM##_ns::update, SYM##_ns::final_) };

using L = crac::crc_lut_e;
#define T16_NOTE "three lookups per byte in one table of 16 (a nibble table)"
#define T32_NOTE "two tables of 16 (the low and the high nibble of a byte), two lookups per byte"

CRAC_CFG(adapter_crac_crc32_lut256, "crac CRC32 LUT256", CRC32_ISO_HDLC, CLS_TABLE256, NULL, crac::change_lut<crac::CRC32, L::LUT256>)
CRAC_CFG(adapter_crac_crc32_lut32, "crac CRC32 LUT32", CRC32_ISO_HDLC, CLS_OTHER, T32_NOTE, crac::change_lut<crac::CRC32, L::LUT32>)
CRAC_CFG(adapter_crac_crc32_lut16, "crac CRC32 LUT16", CRC32_ISO_HDLC, CLS_TABLE16, T16_NOTE, crac::change_lut<crac::CRC32, L::LUT16>)
CRAC_CFG(adapter_crac_crc16_lut256, "crac CRC16_CCITT_FALSE LUT256", CRC16_IBM_3740, CLS_TABLE256, NULL, crac::change_lut<crac::CRC16_CCITT_FALSE, L::LUT256>)
CRAC_CFG(adapter_crac_crc16_lut32, "crac CRC16_CCITT_FALSE LUT32", CRC16_IBM_3740, CLS_OTHER, T32_NOTE, crac::change_lut<crac::CRC16_CCITT_FALSE, L::LUT32>)
CRAC_CFG(adapter_crac_crc16_lut16, "crac CRC16_CCITT_FALSE LUT16", CRC16_IBM_3740, CLS_TABLE16, T16_NOTE, crac::change_lut<crac::CRC16_CCITT_FALSE, L::LUT16>)
CRAC_CFG(adapter_crac_crc8_lut256, "crac CRC8 LUT256", CRC8_SMBUS, CLS_TABLE256, NULL, crac::change_lut<crac::CRC8, L::LUT256>)
CRAC_CFG(adapter_crac_crc8_lut32, "crac CRC8 LUT32", CRC8_SMBUS, CLS_OTHER, T32_NOTE, crac::change_lut<crac::CRC8, L::LUT32>)
CRAC_CFG(adapter_crac_crc8_lut16, "crac CRC8 LUT16", CRC8_SMBUS, CLS_TABLE16, T16_NOTE, crac::change_lut<crac::CRC8, L::LUT16>)
