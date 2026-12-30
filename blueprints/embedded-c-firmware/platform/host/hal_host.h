#ifndef TSIR_HAL_HOST_H
#define TSIR_HAL_HOST_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "hal.h"

/* Host simulator for local tests and the host image. It models time, sensor
 * readings, alarm output, and watchdog kicks. It is not a hardware driver. */
struct host_hal_state {
    uint32_t now_ms;
    uint32_t step_ms;
    const int32_t *readings;
    size_t reading_count;
    size_t reading_next;
    bool fail_next_read;
    uint32_t watchdog_kicks;
    bool alarm_on;
    uint32_t alarm_changes;
};

void host_hal_init(struct host_hal_state *state, struct hal *hal, const int32_t *readings, size_t reading_count, uint32_t step_ms);

#endif
