/* app_timer with APP_TIMER_FREERUNNING_COUNTER alone: the default model, whose counter keeps counting past the target count (README.rst "Choosing a counter option") (adapter_app_timer.h). */
#define APP_TIMER_FREERUNNING_COUNTER
#define AT_NAME adapter_app_timer_fr
#define AT_PFX at_fr_
#define AT_TITLE "app_timer, free-running counter (C)"
#include "adapter_app_timer.h"
