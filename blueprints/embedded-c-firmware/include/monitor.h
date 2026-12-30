#ifndef TSIR_MONITOR_H
#define TSIR_MONITOR_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "hal.h"

#define MONITOR_WINDOW_SIZE 8

/* Application state. All storage is fixed-size; no heap allocation. */
struct monitor {
    const struct hal *hal;
    int32_t high_threshold;
    int32_t low_threshold;
    int32_t samples[MONITOR_WINDOW_SIZE];
    size_t sample_count;
    size_t sample_next;
    uint32_t sensor_errors;
    uint32_t watchdog_kicks;
    bool alarm_on;
    bool initialized;
};

/* Initialize the state machine. Returns 0 on success. */
int monitor_init(struct monitor *monitor, const struct hal *hal, int32_t high_threshold, int32_t low_threshold);

/* Run one polling step: read sensor, update window, apply hysteresis, feed watchdog.
 * Returns 0 on success, non-zero when the sensor read failed. */
int monitor_step(struct monitor *monitor, uint32_t *now_ms);

/* Copy up to max_samples recent samples in chronological order. Returns the count copied. */
size_t monitor_recent_samples(const struct monitor *monitor, int32_t *out_samples, size_t max_samples);

#endif
