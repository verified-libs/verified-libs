/* {{title}} ({{url}}, pinned in libs.lock at {{pin}}): its adapter of the CRC kind (crc.h), laid by
 * lab/tools/model/starter.py. By hand (RUNBOOK 4.7 step 2): this file's body from the library's own words, each with
 * its lines at the pin, and this comment; then remove the #error. Its configurations (configs.txt): {{ids}}. */
#include "adapters.h"

#error "{{lib}}: the adapter's body is written by hand (RUNBOOK 4.7 step 2)"

/* one per configuration, with C linkage (adapters.h declares them):
 * extern "C" const crc_adapter adapter_... = { "<the library's own name for it>", "{{lib}}", <crc_id>, <crc_class>,
 *     <slice>, <table_in_ram>, <note or NULL>, <init or NULL>, <one-shot crc>, CRC_STREAM(<begin>, <update>, <final>) }; */
