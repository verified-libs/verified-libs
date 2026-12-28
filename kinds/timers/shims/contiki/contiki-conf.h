/* The platform configuration a Contiki-NG build takes (contiki-conf.h, from
 * the platform), for the timers kind: a 32-bit clock (CLOCK_CONF_SIZE 4, as a
 * platform with a 32-bit tick sets it, so that the wrap is tested) of 1000
 * ticks a second; Contiki-NG's defaults otherwise (contiki-default-conf.h). */
#pragma once
#define CLOCK_CONF_SIZE 4
#define CLOCK_CONF_SECOND 1000
