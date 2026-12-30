#ifndef TSIR_HAL_H
#define TSIR_HAL_H

#include <stdbool.h>
#include <stdint.h>

/* Hardware abstraction boundary. A real board supplies one implementation. */
struct hal {
    void *ctx;
    /* Milliseconds since boot, monotonic. */
    uint32_t (*now_ms)(void *ctx);
    /* Read a raw sensor value. Return 0 on success, non-zero on bus error. */
    int (*read_sensor)(void *ctx, int32_t *out_value);
    /* Drive the alarm output. */
    void (*set_alarm)(void *ctx, bool on);
    /* Feed the watchdog. Must be called at a bounded interval. */
    void (*watchdog_kick)(void *ctx);
    /* Write one diagnostic line. Must not allocate. */
    void (*log_line)(void *ctx, const char *line);
};

#endif
