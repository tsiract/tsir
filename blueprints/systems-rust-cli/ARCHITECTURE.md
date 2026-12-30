# Architecture: Systems CLI with Rust

## Boundaries

| Module | Responsibility |
| --- | --- |
| `src/lib.rs` | Pure library: walk, hash, compare, group, delete plan. No CLI parsing. |
| `src/main.rs` | Argument parsing, text output, exit codes. Calls the library only. |

## Decisions

- **Standard library only.** The tool needs no web framework, async runtime, database, or serialization crate. This keeps build time, binary size, and dependency review small.
- **Streaming hash.** Files are read in 8 KiB blocks, so memory use stays constant regardless of file size.
- **Hash plus exact compare.** Size filters first, a 64-bit FNV-1a hash narrows candidates, and a byte-for-byte check confirms equality. Hash collisions cannot delete a unique file.
- **Safe deletion.** Dry run is the default. `--confirm-delete` is explicit, keeps one copy per group, and removes duplicates only after a successful scan.
- **No symlink following.** Symlinks are skipped so the walk cannot loop or escape the selected directory.
- **Explicit errors.** Library functions return `io::Result`; the binary prints `error: ...` to stderr and exits with code 2.
- **No unsafe code.** The crate uses `#![forbid(unsafe_code)]`.
- **Release profile.** LTO, one codegen unit, and stripped symbols keep the binary small. No size or speed claim is recorded without measurement.

## Not included

- No database, daemon, HTTP server, or background worker.
- No cross-platform validation beyond the development host.
- No automatic deletion without confirmation.
