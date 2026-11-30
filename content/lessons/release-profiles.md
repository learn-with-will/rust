---
slug: release-profiles
title: "Release profiles"
topic: tooling
kind: concept
summary: "Cargo's dev and release profiles: what --release changes, the default settings that differ, and how to customize a profile in Cargo.toml."
goal: "Explain the dev and release profiles, build with --release, name the default settings that differ, and change one with a [profile] section."
requires: [cargo-projects, scalar-types, panics]
api: ["cargo build --release", "[profile.release]", "opt-level"]
tags: [cargo, profiles, optimization, overflow]
related: [cargo-projects, workspaces, panics]
---
## Why you need it

> **Key idea:** the same code is built **two ways**: quickly while you work, and optimized for the
> café's real till.

Every `cargo run` so far printed "Finished `dev` profile [unoptimized + debuginfo]". That build is
made for you, the developer: it compiles fast, keeps information for debugging and checks for integer
overflow. The program the café runs all day should instead be as fast as possible, and nobody will
recompile it a hundred times a day.

> **Profile:** a named set of settings that decide how Cargo compiles your code. The two you use all
> the time are `dev` (the default) and `release` (with `--release`).

## dev and release

> **Key idea:** `--release` turns on **optimizations** and turns off some **debug checks**.

- `cargo build` and `cargo run` use **`dev`** and put the program in `target/debug`.
- `cargo build --release` and `cargo run --release` use **`release`** and put it in `target/release`.
- `cargo test` uses **`test`**, a profile based on `dev`, with its programs under `target/debug`.

The Cargo Book lists every default setting. The ones that differ most:

| Setting | dev | release |
|---|---|---|
| `opt-level` (how hard to optimize) | `0` | `3` |
| `debug` (debugging information) | `true` | `false` |
| `overflow-checks` | `true` | `false` |
| `debug-assertions` | `true` | `false` |
| `incremental` (reuse earlier work) | `true` | `false` |

Higher `opt-level` makes the compiler work harder so the program runs faster; that's why release
builds take longer. Benchmark only release builds: a debug build's speed says little about the real
program.

## The difference you can see

> **Key idea:** with the defaults, an integer overflow **panics** in dev and **wraps** in release.

Lesson 2.2 described this; here it is for real. The till adds up cups sold in a `u8`, which holds at
most 255:

```rust
// src/main.rs
fn main() {
    let cups_sold: Vec<u8> = vec![200, 60];
    let mut total: u8 = 0;
    for cups in &cups_sold {
        total += cups;
    }
    println!("Total cups: {total}");
}
```

```bash
cargo run
```

```text
thread 'main' (21688) panicked at src\main.rs:5:9:
attempt to add with overflow
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
error: process didn't exit successfully: `target\debug\cafe.exe` (exit code: 101)
```

```bash
cargo run --release
```

```text
    Finished `release` profile [optimized] target(s) in 0.13s
     Running `target\release\cafe.exe`
Total cups: 4
```

200 + 60 = 260 doesn't fit in a `u8`. The debug build stops at once; the release build wraps around
and quietly reports 4 cups, a wrong number with no warning. (The real fix is a bigger type, such as
`u32`.)

## Changing a profile

> **Key idea:** a **`[profile.name]`** section in `Cargo.toml` overrides only the settings it lists.

If the café would rather crash than print wrong totals, it can keep overflow checks in release builds:

```toml
# Cargo.toml
[package]
name = "cafe"
version = "0.1.0"
edition = "2024"

[dependencies]

[profile.release]
overflow-checks = true
```

```bash
cargo run --release
```

```text
thread 'main' (6484) panicked at src\main.rs:5:9:
attempt to add with overflow
```

Every setting not listed keeps its default: this release build is still optimized. In a workspace
(lesson 12.2), profiles are set once, in the workspace's top `Cargo.toml`. Other useful settings
include `panic = "abort"` (lesson 6.1) and `opt-level = 1` in `[profile.dev]` when a debug build is
too slow to use.

> **You might think:** a release build is just a debug build with the symbols removed.
> **Actually:** it is compiled differently (optimized) **and** behaves differently: with default
> settings, integer overflow and `debug_assert!` checks are gone.

## Common mistakes

- **Measuring speed with `cargo run`.** That's an unoptimized debug build; use `--release`.
- **Testing only in debug.** Overflow and `debug_assert!` behave differently in release; run the tests
  with `cargo test --release` too.
- **Looking for the program in `target/debug` after `--release`.** It's in `target/release`.
- **Setting profiles in a workspace member's `Cargo.toml`.** Cargo ignores them there, with a warning;
  use the workspace root.

## Going further

- *The Rust Programming Language*, [Customizing Builds with Release Profiles](https://doc.rust-lang.org/book/ch14-01-release-profiles.html)
- *The Cargo Book*, [Profiles](https://doc.rust-lang.org/cargo/reference/profiles.html)

## Recap

- `dev` is the default profile; `--release` uses `release`, built into `target/release`.
- Release builds optimize (`opt-level = 3`) and drop debug info and overflow checks by default.
- With defaults, integer overflow panics in dev and wraps in release.
- `[profile.release]` (or `[profile.dev]`) in `Cargo.toml` overrides only the listed settings.

**You now know how Cargo builds for development and for real use.** Next, lesson 12.2 grows the café's
code into several packages in one workspace.
