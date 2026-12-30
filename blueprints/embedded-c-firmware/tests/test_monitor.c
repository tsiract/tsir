#include <stdint.h>
#include <stdio.h>

#include "hal.h"
#include "hal_host.h"
#include "monitor.h"

static int failures = 0;

static void check(int condition, const char *message) {
    if (!condition) {
        fprintf(stderr, "FAIL: %s\n", message);
        failures++;
    }
}

static void test_alarm_hysteresis(void) {
    static const int32_t readings[] = {30, 72, 65, 41, 39, 38};
    struct host_hal_state host;
    struct hal hal;
    struct monitor monitor;
    host_hal_init(&host, &hal, readings, 6, 1000);
    check(monitor_init(&monitor, &hal, 70, 40) == 0, "init succeeds");
    check(monitor.alarm_on == false, "alarm starts off");

    for (size_t index = 0; index < 6; index++) {
        check(monitor_step(&monitor, NULL) == 0, "step succeeds");
        if (index == 0) {
            check(monitor.alarm_on == false, "alarm stays off below high threshold");
        } else if (index == 1) {
            check(monitor.alarm_on == true, "alarm turns on at high threshold");
        } else if (index <= 3) {
            check(monitor.alarm_on == true, "alarm holds between thresholds");
        } else {
            check(monitor.alarm_on == false, "alarm turns off at low threshold");
        }
    }
    check(host.alarm_changes == 2, "alarm output changed twice");
}

static void test_sensor_error_keeps_watchdog(void) {
    static const int32_t readings[] = {75, 75};
    struct host_hal_state host;
    struct hal hal;
    struct monitor monitor;
    host_hal_init(&host, &hal, readings, 2, 1000);
    check(monitor_init(&monitor, &hal, 70, 40) == 0, "init succeeds");
    check(monitor_step(&monitor, NULL) == 0, "first step succeeds");
    check(monitor.alarm_on == true, "alarm on after high reading");
    host.fail_next_read = true;
    check(monitor_step(&monitor, NULL) != 0, "sensor error is reported");
    check(monitor.sensor_errors == 1, "sensor error is counted");
    check(monitor.alarm_on == true, "alarm state is kept on sensor error");
    check(host.watchdog_kicks == 2, "watchdog stays fed on sensor error");
}

static void test_ring_buffer_is_bounded(void) {
    static const int32_t readings[] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    struct host_hal_state host;
    struct hal hal;
    struct monitor monitor;
    host_hal_init(&host, &hal, readings, 10, 1000);
    check(monitor_init(&monitor, &hal, 70, 40) == 0, "init succeeds");
    for (size_t index = 0; index < 10; index++) {
        check(monitor_step(&monitor, NULL) == 0, "step succeeds");
    }
    check(monitor.sample_count == MONITOR_WINDOW_SIZE, "sample count is capped");
    int32_t recent[MONITOR_WINDOW_SIZE];
    size_t count = monitor_recent_samples(&monitor, recent, MONITOR_WINDOW_SIZE);
    check(count == MONITOR_WINDOW_SIZE, "returns capped window");
    for (size_t index = 0; index < MONITOR_WINDOW_SIZE; index++) {
        check(recent[index] == (int32_t)(index + 3), "window keeps newest samples in order");
    }
}

static void test_invalid_init_is_rejected(void) {
    struct monitor monitor;
    check(monitor_init(&monitor, NULL, 70, 40) != 0, "null HAL is rejected");
    struct host_hal_state host;
    struct hal hal;
    static const int32_t readings[] = {1};
    host_hal_init(&host, &hal, readings, 1, 1000);
    check(monitor_init(&monitor, &hal, 40, 40) != 0, "threshold order is validated");
    check(monitor_init(&monitor, &hal, 30, 40) != 0, "low must be below high");
}

static void test_now_ms_is_reported(void) {
    static const int32_t readings[] = {10, 20};
    struct host_hal_state host;
    struct hal hal;
    struct monitor monitor;
    host_hal_init(&host, &hal, readings, 2, 500);
    check(monitor_init(&monitor, &hal, 70, 40) == 0, "init succeeds");
    uint32_t now_ms = 99;
    check(monitor_step(&monitor, &now_ms) == 0, "step succeeds");
    check(now_ms == 0, "first timestamp is host time");
    check(monitor_step(&monitor, &now_ms) == 0, "second step succeeds");
    check(now_ms == 500, "timestamp advances by step");
}

int main(void) {
    test_alarm_hysteresis();
    test_sensor_error_keeps_watchdog();
    test_ring_buffer_is_bounded();
    test_invalid_init_is_rejected();
    test_now_ms_is_reported();
    if (failures > 0) {
        fprintf(stderr, "%d test check(s) failed\n", failures);
        return 1;
    }
    printf("embedded monitor host tests passed\n");
    return 0;
}
