#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#include "hal.h"
#include "hal_host.h"
#include "monitor.h"

#define HOST_STEPS 12
#define HOST_HIGH_THRESHOLD 70
#define HOST_LOW_THRESHOLD 40

int main(void) {
    static const int32_t readings[HOST_STEPS] = {25, 35, 55, 72, 80, 68, 50, 39, 30, 75, 41, 22};
    struct host_hal_state host;
    struct hal hal;
    host_hal_init(&host, &hal, readings, HOST_STEPS, 1000);

    struct monitor monitor;
    if (monitor_init(&monitor, &hal, HOST_HIGH_THRESHOLD, HOST_LOW_THRESHOLD) != 0) {
        fprintf(stderr, "monitor init failed\n");
        return 1;
    }

    for (size_t step = 0; step < HOST_STEPS; step++) {
        uint32_t now_ms = 0;
        (void)monitor_step(&monitor, &now_ms);
        printf("t=%" PRIu32 "ms alarm=%s\n", now_ms, host.alarm_on ? "on" : "off");
    }

    int32_t recent[MONITOR_WINDOW_SIZE];
    size_t count = monitor_recent_samples(&monitor, recent, MONITOR_WINDOW_SIZE);
    printf("samples=%zu errors=%" PRIu32 " watchdog_kicks=%" PRIu32 " alarm_changes=%" PRIu32 "\n",
           count, monitor.sensor_errors, monitor.watchdog_kicks, host.alarm_changes);
    return 0;
}
