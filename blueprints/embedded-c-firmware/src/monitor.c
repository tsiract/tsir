#include "monitor.h"

int monitor_init(struct monitor *monitor, const struct hal *hal, int32_t high_threshold, int32_t low_threshold) {
    if (monitor == NULL || hal == NULL || hal->now_ms == NULL || hal->read_sensor == NULL ||
        hal->set_alarm == NULL || hal->watchdog_kick == NULL) {
        return -1;
    }
    if (low_threshold >= high_threshold) {
        return -1;
    }
    monitor->hal = hal;
    monitor->high_threshold = high_threshold;
    monitor->low_threshold = low_threshold;
    for (size_t index = 0; index < MONITOR_WINDOW_SIZE; index++) {
        monitor->samples[index] = 0;
    }
    monitor->sample_count = 0;
    monitor->sample_next = 0;
    monitor->sensor_errors = 0;
    monitor->watchdog_kicks = 0;
    monitor->alarm_on = false;
    monitor->initialized = true;
    return 0;
}

int monitor_step(struct monitor *monitor, uint32_t *now_ms) {
    if (monitor == NULL || !monitor->initialized) {
        return -1;
    }
    if (now_ms != NULL) {
        *now_ms = monitor->hal->now_ms(monitor->hal->ctx);
    }

    int32_t value = 0;
    if (monitor->hal->read_sensor(monitor->hal->ctx, &value) != 0) {
        monitor->sensor_errors++;
        /* Keep the current alarm state on a read error and keep the watchdog fed. */
        monitor->hal->watchdog_kick(monitor->hal->ctx);
        monitor->watchdog_kicks++;
        return -1;
    }

    monitor->samples[monitor->sample_next] = value;
    monitor->sample_next = (monitor->sample_next + 1U) % MONITOR_WINDOW_SIZE;
    if (monitor->sample_count < MONITOR_WINDOW_SIZE) {
        monitor->sample_count++;
    }

    if (!monitor->alarm_on && value >= monitor->high_threshold) {
        monitor->alarm_on = true;
        monitor->hal->set_alarm(monitor->hal->ctx, true);
    } else if (monitor->alarm_on && value <= monitor->low_threshold) {
        monitor->alarm_on = false;
        monitor->hal->set_alarm(monitor->hal->ctx, false);
    }

    monitor->hal->watchdog_kick(monitor->hal->ctx);
    monitor->watchdog_kicks++;
    return 0;
}

size_t monitor_recent_samples(const struct monitor *monitor, int32_t *out_samples, size_t max_samples) {
    if (monitor == NULL || !monitor->initialized || out_samples == NULL) {
        return 0;
    }
    size_t count = monitor->sample_count < max_samples ? monitor->sample_count : max_samples;
    size_t start = (monitor->sample_next + MONITOR_WINDOW_SIZE - count) % MONITOR_WINDOW_SIZE;
    for (size_t index = 0; index < count; index++) {
        out_samples[index] = monitor->samples[(start + index) % MONITOR_WINDOW_SIZE];
    }
    return count;
}
