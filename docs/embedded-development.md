# Embedded Development and Hardware Compatibility

C is the default language for microcontroller and embedded development. This document defines the hardware selection process, embedded engineering rules, platform notes, and validation requirements.

See `docs/adr/0005-c-first-embedded.md`, skills `embedded-c-development` and `embedded-platform-selection`, and `docs/platform-compatibility.md`.

## Language selection

| Language | Position | When to choose |
| --- | --- | --- |
| C | Default | Firmware, bare-metal, drivers, peripherals, RTOS work, bootloaders, resource-constrained devices, and C-first vendor SDKs |
| C++ | Selectable | Abstractions, existing C++ libraries, or ecosystem give a real advantage on the target |
| Rust | Selectable | Target hardware and toolchain support it and memory safety or maintainability justifies the cost |
| Other | Selectable with justification | The hardware, SDK, or project requirements make another language the practical choice |

Do not force Rust when the vendor SDK and toolchain are C-first and Rust support is incomplete. Do not force C when the platform has a better-supported language or development environment. Record the choice and reasons in the project ADR.

## Hardware evaluation before toolchain selection

Identify:

- Microcontroller or processor model and board revision.
- Architecture and instruction set.
- Available RAM and flash storage.
- Clock speed and power constraints.
- Supported compiler and toolchain.
- Vendor SDK availability and version.
- Peripheral requirements: GPIO, timers, ADC, DAC, UART, SPI, I2C, CAN, USB, Wi-Fi, Bluetooth, camera, display, or others.
- Communication protocols and timing requirements.
- RTOS or bare-metal requirement.
- Debugging and flashing capability: probe, bootloader, JTAG/SWD, serial boot, or other.
- Target hardware availability for tests.
- Supply, lifecycle, and second-source risk when relevant.

## Platform families and ecosystems

Do not assume these platforms share toolchains or SDKs.

| Platform family | Typical SDK/toolchain approach | Notes to verify |
| --- | --- | --- |
| ESP32 family | ESP-IDF, compiler toolchain from the vendor, or a supported framework | Wi-Fi/Bluetooth support and variants differ by chip. Verify the exact module, flash layout, and SDK version. |
| STM32 family | STM32Cube ecosystem, vendor HAL/LL, and a suitable Arm toolchain | Device families differ in peripherals, memory, and boot behavior. Verify the board support package. |
| RP2040 / RP2350 | Raspberry Pi Pico SDK and toolchain | Check SDK and board revision support. PIO and boot behavior need hardware verification. |
| AVR / ATmega | Vendor toolchain and board support packages | Limited RAM and flash. Avoid heavy abstractions and dynamic allocation. |
| ARM Cortex-M | Vendor SDK or CMSIS-based toolchain | Core support is not board support. Verify startup, linker script, debug probe, and vendor SDK. |
| RISC-V microcontrollers | Vendor SDK and RISC-V toolchain | Check extension support, debug support, and vendor SDK maturity for the exact chip. |
| Other platforms | Official vendor SDK and toolchain | Verify maintenance, compiler support, and hardware availability for the target. |

## Engineering requirements

- Prefer the official vendor SDK when it gives the most reliable hardware support.
- Use the appropriate cross-compilation toolchain and pin versions in project documentation.
- Keep hardware-specific code isolated from application logic. A hardware abstraction layer is useful only when it provides real portability or testability.
- Use explicit memory management and bounded allocation.
- Avoid unnecessary heap allocation. Prefer static allocation, fixed-size pools, and explicit buffer bounds where suitable.
- Handle interrupts and concurrency safely. Use `volatile` and atomic operations correctly. Do not block or allocate in interrupt handlers.
- Provide explicit error handling and recovery behavior. Define what happens on sensor failure, bus error, brown-out, or watchdog reset.
- Include watchdog and fault-handling strategies where appropriate for the product.
- Account for flash wear, power loss, and persistent storage limits. Define what must survive reset and how to detect incomplete writes.
- Validate external inputs and hardware readings at boundaries.
- Do not apply desktop or web architecture patterns to firmware.
- Do not introduce Tokio or another general-purpose async runtime without confirming target compatibility, stack/memory use, and scheduling behavior.
- Do not assume an operating system, filesystem, threads, or dynamic allocation exists.
- Keep build output and firmware images out of version control. Do not commit secrets, keys, or provisioning credentials.

## Required project documentation

Every embedded project documents:

- Target board and MCU.
- Compiler and toolchain versions.
- SDK and framework versions.
- Flash and RAM usage.
- Firmware image size.
- Flashing and debugging instructions.
- Hardware test requirements and test setup.
- Known hardware limitations and untested behavior.

## Build and validation commands

Provide reproducible commands for the items that apply:

- Build firmware.
- Run host-side tests for pure logic.
- Run hardware-in-the-loop or simulator tests.
- Flash the target.
- Inspect memory and firmware size.
- Clean build artifacts.

Use real Makefile targets that call the actual build system. Do not create fake targets that only echo success. Example shape:

```makefile
dev:            # build and flash for iterative hardware work, or start the supported simulator/debug flow
kill:           # stop owned debug/simulator processes; release owned ports or debug locks
check:          # build with warnings as errors, run host tests, check size budget, and run simulation if available
build:          # cross-compile firmware image
flash:          # flash the exact declared target board
size:           # report flash, RAM, and image size with the toolchain's size tool
```

Use the vendor toolchain for the real commands. A firmware project may not have a long-running dev server. In that case `make dev` must still be meaningful: for example, build, flash, and open the declared debug workflow without leaving unrelated processes behind.

Testing rules:

- Test pure logic on the host when useful.
- Test on the actual target board for hardware behavior, timing, peripherals, interrupts, and power-related behavior.
- A simulator result is not hardware validation. State clearly what was run on real hardware and what was not.
- Do not claim hardware validation if the target device was not tested.

## Official references

Use the vendor documentation for the exact board and SDK version. Common starting points:

- ESP-IDF documentation: https://docs.espressif.com/projects/esp-idf/en/latest/
- STM32Cube documentation: https://www.st.com/en/development-tools/stm32cube.html
- Raspberry Pi Pico SDK: https://www.raspberrypi.com/documentation/microcontrollers/
- Microchip AVR tools: https://www.microchip.com/en-us/development-tools-tools-and-software
- Arm CMSIS: https://www.arm.com/technologies/cmsis
- RISC-V documentation: https://riscv.org/technical/specifications/

Verify the exact toolchain, SDK, and board support package versions at project start.
