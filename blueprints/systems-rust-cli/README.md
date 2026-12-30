# Blueprint: Systems CLI with Rust

A small, complete Rust command-line tool that finds duplicate files by content and removes them only when explicitly confirmed.

It follows the TSIR systems default: stable Rust, no web framework, no runtime, no database, minimal dependencies (the standard library only), explicit error handling, and a single binary.

## Layout

```text
src/lib.rs          Library: file walking, streaming hash, duplicate grouping, delete plan
src/main.rs         Thin CLI: argument parsing, output, exit codes
tests/cli.rs        Integration tests for the library and the binary
Makefile            install, dev, kill, check, build, test, clean
```

## Behavior

- Walks a directory recursively in a stable sorted order. Symbolic links are skipped.
- Skips empty files.
- Groups candidates by size, then a 64-bit FNV-1a streaming hash, then a byte-for-byte check. A hash collision never causes a false match.
- Never deletes files in the default `--dry-run` mode.
- `--confirm-delete` removes duplicate copies and keeps the first sorted path in each group.
- Exit code `0` on success and `2` for usage or I/O errors.

## Setup

Requirements: stable Rust with `rustfmt` and `clippy`.

```sh
make install
make check
make dev
```

`make dev` creates sample files under `.dev/sample`, then runs a dry-run scan. `make kill` removes `.dev/`.

## Commands

| Command | Purpose |
| --- | --- |
| `make install` | Fetch Cargo dependencies (the project has none). |
| `make dev` | Build and run a dry-run scan on sample files. |
| `make kill` | Remove the `.dev` sample workspace. |
| `make check` | `cargo fmt --check`, `cargo clippy -D warnings`, `cargo test`, release build. |
| `make build` | Build the optimized binary at `target/release/tsir-dedup`. |
| `make test` | Run unit and integration tests. |
| `make clean` | Stop local work and remove build output. |

## Verification

`make check` runs locally on the development host. Cross-compilation to other operating systems needs their linkers and targets and was NOT RUN. No benchmark or throughput claim is made.
