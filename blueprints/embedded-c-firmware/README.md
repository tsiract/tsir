# Blueprint: Embedded C Firmware Core

A small, complete C firmware core for a threshold monitor. It shows the TSIR embedded default: C, a hardware abstraction boundary, fixed-size storage, no heap allocation, explicit error handling, watchdog handling, and host tests with strict compiler warnings.

> **Sample firmware core with host-only verification.** The host simulator build and tests pass. Hardware build, flashing, and on-target tests are NOT RUN because no board or vendor SDK is selected. Do not treat the host result as hardware validation.

## Target status

- Target board and MCU: **NOT SELECTED**. The embedded rules require hardware selection before final language and toolchain selection. See the `embedded-platform-selection` skill.
- SDK and toolchain: **NOT SELECTED**. None is bundled or assumed.
- Host simulator build and tests: verified with the local C compiler (`cc -std=c11` strict warnings).
- Hardware build, flashing, and on-target tests: **NOT RUN**. No hardware claim is made.

This blueprint is the portable firmware core and host simulation reference. When a board is selected, add a board HAL implementation of `struct hal`, a vendor SDK build target, a linker script, and real on-target tests. Keep board-specific code behind `struct hal`.

## Layout

```text
include/hal.h                  Hardware abstraction boundary (time, sensor, alarm, watchdog, log)
include/monitor.h              Fixed-size application state and API
src/monitor.c                  Pure application logic: sampling window, alarm hysteresis, errors
platform/host/hal_host.h/.c    Host simulator for tests and the host image
app/main.c                     Firmware loop using the HAL boundary
tests/test_monitor.c           Host tests with assert-style checks
Makefile                       dev, kill, check, build, test, size, flash, clean
```

## Behavior

- Reads a sensor each step and stores the newest values in a fixed 8-entry window.
- Alarm turns on at the high threshold and off at the low threshold (hysteresis).
- A sensor read error is counted, keeps the alarm state, and still feeds the watchdog.
- All storage is fixed-size. There is no `malloc`, no OS dependency, and no dynamic dispatch.
- Invalid initialization (missing HAL callbacks, low threshold not below high) is rejected.

## Setup and checks

Requirements: a C11 compiler (`cc`) and `make`.

```sh
make check
make dev
```

`make check` builds both the host image and host tests with `-Wall -Wextra -Werror -pedantic -Wconversion -Wshadow`, runs the tests, reports host section sizes with `size`, and prints `SKIP hardware` because no target board is configured.

`make dev` builds and runs the host simulation image. `make kill` removes local run state. `make flash` fails with a clear message until a real board and flashing toolchain are configured.

## Commands

| Command | Purpose |
| --- | --- |
| `make dev` | Build and run the host simulator firmware image. |
| `make kill` | Remove local run state. |
| `make check` | Strict build, host tests, size report, and explicit hardware skip. |
| `make build` | Build `build/firmware_host`. |
| `make test` | Build and run host-side tests. |
| `make size` | Report host image section sizes. |
| `make flash` | Refuse with a clear message until a board and toolchain exist. |
| `make clean` | Remove build output and local run state. |

## Hardware test requirements when a board is selected

Record the board revision, MCU, compiler, SDK, flash and RAM limits, image size, flashing and debug instructions, and test setup. Test peripherals, interrupts, timing, watchdog reset, and power behavior on the real board. A host simulator result is not hardware validation.
