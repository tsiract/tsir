# Sample Blueprint: Desktop with Tauri 2 and Svelte 5

> **Sample only. Not built, packaged, or tested here.**
>
> This blueprint is generated as a reference sample of the TSIR desktop default: Tauri 2, Rust, and Svelte 5. The machine that produced it has no Tauri CLI or desktop packaging toolchain, so no Windows, macOS, or Linux bundle was built or run. The code shows the intended structure and boundaries. It is not validated evidence.
>
> Before using it, install the Tauri 2 prerequisites for the target operating system, run `bun install`, and run `make check`. Test the package on every claimed OS.

## What the sample shows

- Tauri 2 window configuration and a minimal Rust command boundary.
- A Svelte 5 + TypeScript strict interface.
- Typed IPC through a Tauri command.
- Least-privilege capability configuration.
- A `Makefile` with `install`, `dev`, `kill`, `check`, and `clean`.

The sample uses a tiny app-info command instead of the shared booking contract. It demonstrates the desktop structure only. Replace it with the real product requirements and record the desktop decision in the project ADR.

## Layout

```text
index.html                    Vite entry page
src/main.ts                   Mounts the Svelte app
src/App.svelte                Svelte 5 interface
src/types.ts                  Shared request and response types
src-tauri/Cargo.toml          Rust crate and Tauri dependencies
src-tauri/tauri.conf.json     Tauri 2 configuration
src-tauri/capabilities/       Least-privilege capabilities
src-tauri/src/lib.rs          Tauri command and app builder
src-tauri/src/main.rs         Binary entry point
scripts/dev.sh, kill.sh       Local process management
Makefile                      install, dev, kill, check, clean
```

## Setup

Requirements when you decide to validate it:

- Rust stable with Cargo.
- Bun.
- Tauri 2 prerequisites for the target OS (system WebView libraries and build tools).
- An operating-system packaging toolchain for installers or bundles.

```sh
bun install
make check
make dev
```

## Commands

| Command | Purpose |
| --- | --- |
| `make install` | Install frontend packages with Bun. |
| `make dev` | Stop old dev processes, then start the Tauri development app. |
| `make kill` | Stop only the dev process started by this project. |
| `make check` | Run the frontend type check and Rust `cargo check` when the toolchains exist; print `SKIP` otherwise. |
| `make clean` | Stop local work and remove frontend and Rust build output. |

## Verification status

- Static sample files: present.
- Toolchain build: **NOT RUN**.
- Desktop package: **NOT RUN**.
- Windows, macOS, Linux runtime tests: **NOT RUN**.

Do not claim desktop validation until the app is built, packaged, and tested on the claimed operating systems.
