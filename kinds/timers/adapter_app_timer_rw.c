/* app_timer with APP_TIMER_RECONFIG_WITHOUT_STOPPING alone: the default model, whose counter takes a new period while it runs (README.rst "Re-configure counter without stopping & restarting it") (adapter_app_timer.h). */
#define APP_TIMER_RECONFIG_WITHOUT_STOPPING
#define AT_NAME adapter_app_timer_rw
#define AT_PFX at_rw_
#define AT_TITLE "app_timer, reconfigured without stopping (C)"
#include "adapter_app_timer.h"
