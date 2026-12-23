/* app_timer with APP_TIMER_CONTINUOUS_COUNTER: a hardware model whose counter keeps counting, and keeps its value, while a new period is set (README.rst "Continuous counter") (adapter_app_timer.h). */
#define APP_TIMER_CONTINUOUS_COUNTER
#define AT_NAME adapter_app_timer_cc
#define AT_PFX at_cc_
#define AT_TITLE "app_timer, continuous counter (C)"
#include "adapter_app_timer.h"
