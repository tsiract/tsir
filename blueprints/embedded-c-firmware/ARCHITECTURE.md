# Architecture: Embedded C Firmware Core

## Boundaries

| Module | Responsibility |
| --- | --- |
| `include/hal.h` | Hardware boundary: time, sensor read, alarm output, watchdog kick, log line. |
| `src/monitor.c` | Pure application logic: fixed sample window, alarm hysteresis, error counting. No hardware access. |
| `platform/host/hal_host.c` | Host simulator of the HAL. For tests and the host image only. |
| `app/main.c` | Firmware loop and wiring of the selected HAL. |
| `tests/test_monitor.c` | Host-side tests for logic and HAL interaction. |

## Decisions

- **C11 with strict warnings.** The embedded default is C. `-Wall -Wextra -Werror -pedantic -Wconversion` keeps implicit narrowing and format bugs visible.
- **Fixed-size storage.** The sample window, state, and error counters use static storage. There is no heap allocation, filesystem, OS, or thread dependency.
- **HAL boundary.** Application logic calls only the function pointers in `struct hal`. A real board replaces the host implementation without changing `monitor.c`.
- **Hysteresis.** The alarm turns on at the high threshold and off at the low threshold, so a reading near one threshold does not toggle the output every step.
- **Error handling.** A failed sensor read returns non-zero, increments an error counter, keeps the alarm state, and still feeds the watchdog. The caller can decide retry or backoff policy.
- **Watchdog.** Every step, including a failed sensor read, kicks the watchdog. This bounds the feed interval by the loop cadence.
- **No hardware claim.** No board, MCU, vendor SDK, linker script, or flashing tool is selected or tested. `make check` prints `SKIP hardware` and `make flash` fails until a real target is configured.
- **No interrupt code yet.** Interrupt handlers, peripherals, and power modes depend on the selected MCU and belong in a board module after hardware selection.

## Porting to a real board

1. Complete `embedded-platform-selection`: choose the board, MCU, SDK, compiler, and debug probe.
2. Add a board HAL implementation of `struct hal` in a board-specific directory or file.
3. Add the vendor SDK build, linker script, startup code, and scanner/size checks for flash and RAM limits.
4. Add `flash` and on-target tests for sensor, alarm, watchdog reset, and timing behavior.
5. Update the README with board revision, toolchain version, SDK version, and measured flash/RAM use.
