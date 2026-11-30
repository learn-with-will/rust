---
slug: workspaces
title: "Workspaces"
topic: tooling
kind: task
summary: "Keep the café's library and programs as separate packages in one workspace: one Cargo.lock, one target folder, path dependencies, and cargo run -p."
goal: "Create a workspace with a library package and a binary package, connect them with a path dependency, and build, run and test members with -p."
requires: [packages-and-crates, dependencies, release-profiles]
api: ["[workspace]", "path = \"../cafe-core\"", "cargo run -p"]
tags: [workspaces, cargo, packages, project-structure]
related: [packages-and-crates, dependencies, cafe-cli]
---
## Why you need it

> **Key idea:** a **workspace** is a set of packages that are developed and built **together**.

Lesson 7.1 put the café's logic in a library and the till in `src/main.rs` of the same package. The
café's plans have grown: a command-line tool for the manager (lesson 13.2) and an order server
(chapter 20), each with its own dependencies. Putting everything in one package mixes them; separate
folders with separate builds means downloading and compiling shared libraries several times, and
versions drifting apart.

> **Workspace:** several packages sharing one `Cargo.lock` and one `target` folder, listed in a
> top-level `Cargo.toml` with a `[workspace]` section.

## Try it

**Step 1. The workspace root.** Make an empty folder `cafe` and create a `Cargo.toml` in it with
only a workspace section:

```toml
# Cargo.toml
[workspace]
resolver = "3"
```

This root has no `[package]` of its own; Cargo calls it a **virtual workspace**. `resolver = "3"`
picks the dependency resolver that edition 2024 packages use; in a virtual workspace you must name it,
or Cargo warns that it falls back to an old version.

**Step 2. The members.** Inside the folder, create the library:

```bash
cargo new cafe-core --lib
```

```text
    Creating library `cafe-core` package
      Adding `cafe-core` as member of workspace at `C:\Users\you\projects\cafe`
```

Then the program:

```bash
cargo new cafe-cli
```

```text
    Creating binary (application) `cafe-cli` package
      Adding `cafe-cli` as member of workspace at `C:\Users\you\projects\cafe`
```

Because the folder already is a workspace, `cargo new` adds each new package to the root's `members`
list. The root `Cargo.toml` now reads:

```toml
# Cargo.toml
[workspace]
resolver = "3"
members = ["cafe-cli","cafe-core"]
```

And the layout is:

```text
cafe
├── Cargo.toml
├── cafe-cli
│   ├── Cargo.toml
│   └── src/main.rs
└── cafe-core
    ├── Cargo.toml
    └── src/lib.rs
```

**Step 3. The library.**

```rust
// cafe-core/src/lib.rs
pub fn total_cents(prices: &[u32]) -> u32 {
    prices.iter().sum()
}
```

**Step 4. The program uses the library.** Workspace members don't see each other automatically; the
tool declares the library as a **path dependency**:

```toml
# cafe-cli/Cargo.toml
[package]
name = "cafe-cli"
version = "0.1.0"
edition = "2024"

[dependencies]
cafe-core = { path = "../cafe-core" }
```

and uses it in its `main`:

```rust
// cafe-cli/src/main.rs
fn main() {
    let total = cafe_core::total_cents(&[350, 280]);
    println!("Manager tool: {total} cents");
}
```

For comparison, the library's own `Cargo.toml`, as `cargo new` wrote it:

```toml
# cafe-core/Cargo.toml
[package]
name = "cafe-core"
version = "0.1.0"
edition = "2024"

[dependencies]
```

`path = "../cafe-core"` points to the folder instead of crates.io. In code, the dash becomes an
underscore: `cafe_core::` (lesson 7.1).

**Step 5. Build and run from the root.**

```bash
cargo run -p cafe-cli
```

```text
   Compiling cafe-core v0.1.0 (C:\Users\you\projects\cafe\cafe-core)
   Compiling cafe-cli v0.1.0 (C:\Users\you\projects\cafe\cafe-cli)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.43s
     Running `target\debug\cafe-cli.exe`
Manager tool: 630 cents
```

`-p` (`--package`) picks the member.
Without `-p`, `cargo build` and `cargo test` work on every member at once, so one `cargo test` from
the root runs every package's tests.

## One lock file, one target

> **Key idea:** all members share **one** `Cargo.lock` and **one** `target` folder, at the root.

After the build, the root has a `Cargo.lock` and a `target` folder; the members have neither. That
means:

- every member uses the **same version** of each dependency: if both used `rand`, they'd get one copy;
- a library is **compiled once** for the whole workspace;
- settings that apply to the whole build, such as `[profile.release]` (lesson 12.1), go in the
  **root** `Cargo.toml`. In a member they are ignored, and Cargo warns about it.

The café will add `cafe-server` in chapter 20 by adding it to `members`.

## Installing a program

`cargo install --path cafe-cli` builds the tool in release mode and copies it to `~/.cargo/bin`,
which rustup put on your `PATH` (lesson 1.2), so it runs from anywhere like any other command.
`cargo install some-tool` does the same for a program published on crates.io. Cargo itself can be
extended this way: a program called `cargo-something` on your `PATH` can be run as `cargo something`.

## Common mistakes

- **Forgetting the path dependency.** Being in the same workspace doesn't let a member use another;
  add `name = { path = "../name" }`.
- **A `Cargo.lock` or `target` in a member's folder.** Build from the root; delete stray ones.
- **Leaving out `resolver` in a virtual workspace.** Cargo warns and uses an old resolver; add
  `resolver = "3"`.
- **`cargo run` in a workspace with several programs.** Pick one with `-p name`.

## Going further

- *The Rust Programming Language*, [Cargo Workspaces](https://doc.rust-lang.org/book/ch14-03-cargo-workspaces.html),
  [Installing Binaries with cargo install](https://doc.rust-lang.org/book/ch14-04-installing-binaries.html)
  and [Extending Cargo with Custom Commands](https://doc.rust-lang.org/book/ch14-05-extending-cargo.html)
- *The Cargo Book*, [Workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html) and
  [Resolver versions](https://doc.rust-lang.org/cargo/reference/resolver.html#resolver-versions)

## Recap

- A workspace root `Cargo.toml` has `[workspace]` with `members` (and `resolver = "3"`).
- Members depend on each other with path dependencies: `cafe-core = { path = "../cafe-core" }`.
- All members share one `Cargo.lock`, one `target` folder and the root's profiles.
- `cargo run -p name` picks a member; `cargo build` and `cargo test` cover all of them.
- `cargo install --path name` installs a program into `~/.cargo/bin`.

**You now know how to grow the café's code into several packages.** Next, lesson 12.3 keeps all of it
tidy with rustfmt and Clippy.
