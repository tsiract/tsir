# Embedded C Development

## When to use

Use this skill for microcontroller or embedded firmware implemented in C or for a C-first vendor SDK. Use `embedded-platform-selection` first to establish the board, MCU, SDK, compiler, and toolchain. Read `docs/adr/0005-c-first-embedded.md` and `docs/embedded-development.md` in the TSIR repository for the full decision record and hardware rules.

## Rules

- C is the default embedded language. C++, Rust, and other languages remain selectable when the hardware and SDK justify them.
- Prefer the official vendor SDK when it gives the most reliable hardware support. Use the correct cross-compilation toolchain and pin its version.
- Do not force Rust when the vendor SDK and ecosystem are C-first. Do not force C when the target has a better-supported language or environment.
- Keep hardware-specific code isolated from reusable application logic. Use a hardware abstraction layer only where it gives real portability or testability.
- Enable serious compiler warnings and treat them as errors where the toolchain allows. Use explicit fixed-width integer types and explicit conversions.
- Validate all external inputs, buffer lengths, indices, and hardware readings. Avoid undefined behavior, out-of-bounds access, signed overflow, and uninitialized data.
- Use explicit memory management and bounded allocation. Avoid unnecessary heap allocation. Prefer static allocation, fixed-size pools, and explicit stack budgets where suitable.
- Handle interrupts and concurrency safely. Use `volatile` only for hardware-visible values that need it and use atomics correctly. Keep interrupt handlers short and non-blocking.
- Do not block, allocate, or log heavily in interrupt handlers.
- Provide explicit error handling and recovery behavior. Include watchdog and fault-handling strategies where appropriate.
- Account for flash wear, power loss, and persistent storage limits. Define what survives reset and how to detect incomplete writes.
- Do not introduce Tokio or a general-purpose async runtime without confirming target compatibility and resource suitability.
- Do not assume an OS, filesystem, threads, or dynamic allocation exists.

## Project structure

- Keep board support packages, peripheral drivers, middleware, application logic, and tests in clear directories.
- Keep board-specific pin maps and initialization separate from reusable drivers and logic.
- Put hardware abstraction interfaces where they provide testability or real portability.
- Keep linker scripts, startup code, and SDK configuration visible and documented.
- Keep firmware images, build output, generated files, secrets, and provisioning keys out of version control.

## Resource optimization

- Track flash and RAM use against hard limits. Add size checks to `make check` using the toolchain's size tool.
- Avoid unnecessary heap allocation, recursion, large stack frames, and large temporary buffers.
- Bound every buffer and validate lengths before copy or write.
- Avoid blocking delays in application logic where timers, events, or sleep modes fit.
- Consider clock speed, power modes, watchdog timing, flash wear, and startup time.
- Measure actual memory sections and stack headroom; do not estimate from source alone.

## Testing and checks

- Host-side tests for pure logic, parsers, state machines, and validation where practical.
- Integration tests with the HAL or simulator where useful.
- Test on actual hardware: peripherals, interrupts, timing, reset, power loss, watchdog, and communication bus behavior where relevant.
- A simulator is not hardware validation. Do not claim hardware validation without testing the target device.
- `make check` runs a real cross-build with warnings, host tests, simulator tests if available, and a size check. Fail clearly if the toolchain is missing.
- Record board revision, toolchain version, SDK version, test setup, and untested behavior.

## Platform considerations

- ESP32, STM32, RP2040/RP2350, AVR/ATmega, ARM Cortex-M, and RISC-V have different SDKs, compilers, startup code, linker scripts, debug probes, and boot flows. Verify the exact board.
- Do not reuse another MCU family's flash, linker, or debug instructions without checking.
- Power loss, brown-out, flash wear, and analog behavior need hardware tests when the product depends on them.
- Flash or debug protection can lock a device. Document recovery and unlock risks.
- Vendor SDKs may require license steps or IDEs. Document real setup steps.

## Build and deployment

- Pin compiler, SDK, board support package, and debug tool versions.
- Provide meaningful Makefile targets:
  - `build`: cross-compile the firmware image.
  - `check`: build with warnings enabled, run host tests, check RAM/flash/image size, and run simulation if supported.
  - `flash`: flash the exact declared target board.
  - `size`: report flash, RAM, and image size.
  - `dev`: build, flash, and start the declared debug flow for iterative hardware work, or start the supported simulator flow. It must run `make kill` first if it starts persistent processes.
  - `kill`: stop owned debug or simulator processes and release owned resources. Never kill unrelated processes.
  - `clean`: remove build output.
- Do not create fake targets that only echo success. Use the real toolchain commands.

## Common mistakes

- Forgetting `volatile` or misusing it, and misusing atomics for shared data.
- Blocking, allocating, or doing heavy work in interrupt handlers.
- Unchecked buffer copies, buffer overflows, and implicit narrowing conversions.
- Dynamic allocation and unbounded recursion in constrained devices.
- Copying another MCU family's build or flash instructions.
- Ignoring flash wear, power loss, or watchdog behavior.
- Claiming hardware validation from simulator or build results.
- Adding desktop async runtimes or OS assumptions to firmware.

## Official references

- ESP-IDF: https://docs.espressif.com/projects/esp-idf/en/latest/
- STM32Cube: https://www.st.com/en/development-tools/stm32cube.html
- Raspberry Pi Pico SDK: https://www.raspberrypi.com/documentation/microcontrollers/
- Microchip AVR tools: https://www.microchip.com/en-us/development-tools-tools-and-software
- Arm CMSIS: https://www.arm.com/technologies/cmsis
- RISC-V specifications: https://riscv.org/technical/specifications/

Verify exact toolchain, SDK, and board support package versions at project start.
