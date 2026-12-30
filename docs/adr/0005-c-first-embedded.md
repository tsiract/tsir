# ADR 0005: C-First Microcontroller and Embedded Development

- Status: Accepted
- Date: 2026-12-30
- Scope: microcontroller firmware, bare-metal systems, drivers, peripheral interfaces, RTOS firmware, bootloaders, resource-constrained embedded devices

## Context

Embedded development depends on the exact hardware, vendor SDK, compiler, debug probe, and resource limits. Most vendor SDKs and hardware documentation are C-first. TSIR needs a default that respects hardware support instead of forcing a language that the target toolchain cannot support well.

See `docs/embedded-development.md` and `docs/platform-compatibility.md`.

## Decision

C is the default and preferred programming language for microcontroller and embedded systems development. Use C for:

- Microcontroller firmware and bare-metal development.
- Hardware drivers, peripheral interfaces, GPIO, and interrupt handling.
- Sensor and actuator integrations and low-level device communication.
- RTOS-based firmware.
- Bootloaders and hardware initialization.
- Resource-constrained embedded applications.

C is a default, not an absolute restriction. C++, Rust, and other languages remain selectable alternatives when the hardware, SDK, toolchain, and project requirements justify them.

## Why C is the default

- Broadest vendor SDK and compiler support for MCUs.
- Direct hardware access and predictable low-level control.
- Mature toolchains, debuggers, and board support packages.
- Small runtime footprint on resource-constrained devices.
- Most vendor documentation, examples, and peripheral drivers are C-first.

## Language selection rules

- **C**: default embedded and microcontroller language.
- **C++**: selectable when abstractions, existing C++ libraries, or ecosystem give a meaningful advantage on the target.
- **Rust**: selectable when the target hardware and toolchain support it and memory safety or maintainability justifies it.
- **Other languages**: permitted when justified by the hardware, SDK, and project requirements.

Do not force Rust when the vendor SDK and ecosystem are primarily C. Do not force C when the target platform has a better-supported language or development environment. Record the choice, toolchain, and SDK version in the project ADR.

## Hardware evaluation before selection

Before selecting a language, framework, or SDK, identify:

- Microcontroller or processor model and board revision.
- Architecture and instruction set.
- Available RAM and flash storage.
- Clock speed and power constraints.
- Supported toolchain and vendor SDK.
- Peripheral and communication protocol requirements.
- RTOS or bare-metal requirement.
- Debugging and flashing capability.
- Target hardware availability.

Consider common families such as ESP32, STM32, RP2040/RP2350, AVR/ATmega, ARM Cortex-M, RISC-V, and other relevant platforms. Do not assume they share compiler, SDK, boot flow, or peripheral support.

## Engineering requirements

- Prefer the official vendor SDK when it gives the most reliable hardware support.
- Use the correct cross-compilation toolchain and pin versions.
- Keep hardware-specific code isolated from reusable application logic.
- Use explicit memory management and bounded allocation.
- Avoid unnecessary heap allocation in constrained environments.
- Handle interrupts and concurrency safely. Use `volatile` and atomics appropriately. Do not block in interrupt handlers.
- Use a hardware abstraction layer where it provides meaningful portability.
- Provide explicit error handling and recovery behavior.
- Include watchdog and fault-handling strategies where appropriate.
- Account for flash wear, power loss, and persistent storage limits.
- Test on actual hardware, not only simulators. Do not claim hardware validation without testing the target.

## Build and validation requirements

Document target board and MCU, compiler and toolchain versions, SDK and framework versions, flash and RAM use, firmware image size, flashing and debugging instructions, and hardware test requirements. Provide reproducible commands for building firmware, host-side tests, hardware or simulator tests, flashing, and memory or size inspection.

## Embedded architecture boundaries

- Do not apply desktop or web architecture patterns to firmware.
- Do not introduce Tokio or a general-purpose async runtime without confirming target compatibility and resource suitability.
- Do not assume standard operating system facilities exist.
- Do not assume dynamic allocation is available or desirable.
- Keep board-specific implementations isolated from reusable embedded logic.

## Technical trade-offs

- C gives control and portability but has weak type safety, manual memory management, and common undefined-behavior risks. Use compiler warnings, static analysis, bounds checks, and tests.
- C++ can improve structure and reuse but adds runtime and code-size considerations on small targets. Avoid heavy RTTI, exceptions, and dynamic allocation where unsuitable.
- Rust can improve memory safety but may lack complete vendor SDK, peripheral, debug, or target support on some MCUs. Verify before selecting it.
- C is not automatically the best choice when a vendor supports another language first-class.

## Resource considerations

- Track flash and RAM use against hard limits. Add size checks to `make check`.
- Avoid unnecessary heap allocation, recursion, large stack frames, and blocking delays.
- Bound buffers and validate lengths.
- Consider power modes, clock speed, watchdog timing, and flash wear.
- Measure startup time and interrupt latency where the product requires it.

## Platform limitations

- Compiler, linker scripts, startup code, SDK, debug probe, and boot flow differ by MCU family and board.
- Simulators and host tests cover logic only. Peripheral timing, interrupts, power loss, and analog behavior need real hardware.
- Some SDKs require vendor IDEs or license steps. Document those steps instead of assuming they exist.
- Flash and debug access can be locked or protected. Document recovery and unlock risks.

## Maintenance implications

- Pin compiler, SDK, and board support package versions.
- Keep hardware abstraction boundaries documented.
- Record board revision and test setup.
- Keep firmware images and secrets out of version control.
- Re-run hardware tests after SDK, compiler, or board revision changes.

## References

- ESP-IDF documentation: https://docs.espressif.com/projects/esp-idf/en/latest/
- STM32Cube documentation: https://www.st.com/en/development-tools/stm32cube.html
- Raspberry Pi Pico SDK: https://www.raspberrypi.com/documentation/microcontrollers/
- Microchip AVR tools: https://www.microchip.com/en-us/development-tools-tools-and-software
- Arm CMSIS: https://www.arm.com/technologies/cmsis
- RISC-V specifications: https://riscv.org/technical/specifications/

Verify exact toolchain, SDK, and board support versions at project start.
