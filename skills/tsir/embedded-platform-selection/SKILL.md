# Embedded Platform Selection

## When to use

Use this skill before choosing a language, SDK, compiler, framework, or toolchain for a microcontroller or embedded project, and when validating a proposed embedded platform. Use `embedded-c-development` after the platform and C toolchain are selected. Read `docs/adr/0005-c-first-embedded.md`, `docs/embedded-development.md`, and `docs/platform-compatibility.md`.

## Mandatory sequence

1. Establish the target hardware before final language and toolchain selection. Do not assume a board, chip, or SDK.
2. Identify the exact board and MCU model, revision, architecture, instruction set, RAM, flash, clock, power source, and peripheral list.
3. Identify communication protocols, timing constraints, RTOS or bare-metal needs, boot behavior, and persistent storage needs.
4. Identify debug and flash capability: probe, bootloader, JTAG/SWD, serial boot, vendor tool, or simulator.
5. Confirm target hardware availability for tests. If hardware is unavailable, state that hardware validation is not possible.
6. Verify the vendor SDK, compiler, and toolchain versions that support the exact chip. Check official vendor documentation.
7. Evaluate language options: C is default; C++ when abstractions/ecosystem help; Rust when hardware and toolchain support it and safety or maintainability justifies it; other languages when hardware or SDK requirements justify them.
8. Record the selected board, MCU, SDK, compiler, language, and reasons in the project ADR and README.

## Platform checklist

- Microcontroller or processor model and board revision.
- Architecture and instruction set.
- Available RAM and flash storage.
- Clock speed and power constraints.
- Supported toolchain and compiler version.
- Vendor SDK and board support package version.
- Peripheral requirements.
- Communication protocols.
- RTOS or bare-metal requirement.
- Debugging and flashing capability.
- Target hardware availability.
- Supply, lifecycle, and second-source risk where relevant.

## Platform notes

| Family | Typical ecosystem | Verify before selecting |
| --- | --- | --- |
| ESP32 | ESP-IDF or vendor-supported toolchain | Exact chip/module, Wi-Fi/Bluetooth variant, flash layout, SDK version, debug setup |
| STM32 | STM32Cube, vendor HAL/LL, Arm toolchain | Device family, peripherals, clock setup, board support package, debug probe |
| RP2040 / RP2350 | Raspberry Pi Pico SDK | Board revision, SDK support, PIO needs, debug and boot setup |
| AVR / ATmega | Vendor toolchain and board packages | RAM/flash limits, programmer, clock and fuse settings |
| ARM Cortex-M | Vendor SDK or CMSIS-based toolchain | Core support is not board support; verify startup, linker script, vendor SDK, debug |
| RISC-V MCUs | Vendor SDK and RISC-V toolchain | Extension support, debug support, vendor SDK maturity |
| Other platforms | Official vendor SDK and toolchain | Maintenance, compiler support, hardware availability |

Do not assume all MCU families share one compiler, SDK, linker script, boot flow, debug probe, or peripheral API.

## Language and toolchain decision

- Choose C by default when the vendor SDK and examples are C-first and no clear advantage makes another language better.
- Choose C++ when its abstractions, existing libraries, or vendor ecosystem give a meaningful advantage and resource cost is acceptable.
- Choose Rust when the selected hardware and toolchain support it well and memory safety or maintainability justifies the cost. Verify HAL, peripheral, debug, and SDK coverage for the exact chip and revision.
- Choose another language only when the hardware, SDK, platform, or project requirements justify it.
- Do not force Rust into a C-first vendor ecosystem or force C where the platform has a better-supported language or environment.

## Resource and platform evaluation

- Compare flash, RAM, stack, heap, clock, power, startup time, and peripheral support for the candidate platform.
- Check memory limits before choosing an abstraction, RTOS, TLS stack, filesystem, or language runtime.
- Check whether dynamic allocation is available and desirable. Prefer static or bounded designs on constrained devices.
- Check whether the vendor SDK supports the needed peripherals at the required timing and reliability.
- Check toolchain cross-compilation, reproducible setup, debugger integration, and CI feasibility.
- Check vendor lifecycle, second-source options, and board availability for production.

## Project structure expectations

- Keep board support, startup code, linker scripts, vendor SDK configuration, peripheral drivers, application logic, and tests in clear directories.
- Isolate board-specific pin maps and initialization from reusable drivers and application logic.
- Keep firmware images, build output, generated files, credentials, and provisioning keys out of version control.
- Put hardware abstraction interfaces where they improve portability or host-side testability.

## Testing and validation planning

Before implementation, define the project's reproducible commands for:

- Building firmware with pinned toolchain and SDK versions.
- Running host-side tests.
- Running hardware-in-the-loop or simulator tests.
- Flashing the exact target.
- Inspecting memory and firmware image size.
- Cleaning build output.

Document target board and MCU, compiler and toolchain versions, SDK and framework versions, flash and RAM use, image size, flashing and debugging instructions, and hardware test requirements. Keep build and deployment instructions reproducible with real Makefile targets, not fake echo targets. Run host tests for logic, simulator tests only where useful, and real hardware tests for peripheral, interrupt, timing, power, and reset behavior. Do not claim hardware validation without testing the target device.

## Common mistakes

- Choosing a language or SDK before knowing the exact MCU and board revision.
- Assuming ESP32, STM32, RP2040, AVR, Cortex-M, and RISC-V share toolchains or SDKs.
- Copying flash or linker instructions from another board.
- Selecting Rust or C++ without checking vendor SDK, HAL, debug, and peripheral coverage.
- Ignoring RAM, flash, power, or flash-wear limits.
- Assuming dynamic allocation or an operating system exists.
- Claiming hardware validation from a successful build or simulator run.
- Leaving toolchain and SDK versions unpinned or undocumented.

## Official references

- ESP-IDF: https://docs.espressif.com/projects/esp-idf/en/latest/
- STM32Cube: https://www.st.com/en/development-tools/stm32cube.html
- Raspberry Pi Pico SDK: https://www.raspberrypi.com/documentation/microcontrollers/
- Microchip AVR tools: https://www.microchip.com/en-us/development-tools-tools-and-software
- Arm CMSIS: https://www.arm.com/technologies/cmsis
- RISC-V specifications: https://riscv.org/technical/specifications/

Verify exact toolchain, SDK, and board support versions from official vendor sources at project start.
