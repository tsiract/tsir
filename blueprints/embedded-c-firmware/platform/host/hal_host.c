#include "hal_host.h"

static uint32_t host_now_ms(void *ctx) {
    struct host_hal_state *state = ctx;
    return state->now_ms;
}

static int host_read_sensor(void *ctx, int32_t *out_value) {
    struct host_hal_state *state = ctx;
    if (state->fail_next_read) {
        state->fail_next_read = false;
        return -1;
    }
    if (state->reading_count == 0) {
        *out_value = 0;
        return 0;
    }
    size_t index = state->reading_next;
    if (index >= state->reading_count) {
        index = state->reading_count - 1U;
    } else {
        state->reading_next++;
    }
    *out_value = state->readings[index];
    state->now_ms += state->step_ms;
    return 0;
}

static void host_set_alarm(void *ctx, bool on) {
    struct host_hal_state *state = ctx;
    if (state->alarm_on != on) {
        state->alarm_on = on;
        state->alarm_changes++;
    }
}

static void host_watchdog_kick(void *ctx) {
    struct host_hal_state *state = ctx;
    state->watchdog_kicks++;
}

static void host_log_line(void *ctx, const char *line) {
    (void)ctx;
    (void)line;
}

void host_hal_init(struct host_hal_state *state, struct hal *hal, const int32_t *readings, size_t reading_count, uint32_t step_ms) {
    state->now_ms = 0;
    state->step_ms = step_ms == 0 ? 1000 : step_ms;
    state->readings = readings;
    state->reading_count = reading_count;
    state->reading_next = 0;
    state->fail_next_read = false;
    state->watchdog_kicks = 0;
    state->alarm_on = false;
    state->alarm_changes = 0;

    hal->ctx = state;
    hal->now_ms = host_now_ms;
    hal->read_sensor = host_read_sensor;
    hal->set_alarm = host_set_alarm;
    hal->watchdog_kick = host_watchdog_kick;
    hal->log_line = host_log_line;
}
