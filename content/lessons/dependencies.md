---
slug: dependencies
title: "Dependencies"
topic: packages-and-modules
kind: task
summary: "Use other people's crates: find them on crates.io and docs.rs, add one with cargo add, understand version requirements, Cargo.lock and cargo update."
goal: "Add a crate with cargo add, read its version requirement, explain what Cargo.lock pins and what cargo update changes, and find a crate's documentation."
requires: [packages-and-crates, modules-and-privacy]
api: ["cargo add", "[dependencies]", "cargo update"]
tags: [dependencies, crates-io, cargo, semver]
related: [packages-and-crates, workspaces, serde]
---
## Why you need it

> **Key idea:** thousands of ready-made crates are **one command** away.

The café wants the till to suggest a random "special of the day". Picking a random number well is
harder than it looks, and Rust's standard library doesn't include a random number generator. But
someone has already written one, tested it and published it as a crate.

> **Dependency:** another crate your package uses, listed in the `[dependencies]` section of
> `Cargo.toml`. Cargo downloads and builds it for you.

Rust's public crates live on **crates.io**, the official package registry; their documentation is
generated automatically on **docs.rs**. The Rust Book itself uses the crate `rand` for random
numbers, and so will the café.

## Try it

**Step 1. Add the crate.** In the café project:

```bash
cargo add rand
```

```text
    Updating crates.io index
      Adding rand v0.10.4 to dependencies
             Features:
             + alloc
             + std
             + std_rng
             + sys_rng
             + thread_rng
             - chacha
             - log
             - serde
             - simd_support
             - unbiased
    Updating crates.io index
     Locking 8 packages to highest Rust 1.100.1 compatible versions
```

Cargo looked up the newest version on crates.io (0.10.4 at the time of writing; you may get a newer
0.10) and added one line to `Cargo.toml`:

```toml
# Cargo.toml
[package]
name = "cafe"
version = "0.1.0"
edition = "2024"

[dependencies]
rand = "0.10.4"
```

It also chose exact versions for `rand` and the 7 crates `rand` itself depends on, and wrote them to
`Cargo.lock`. The list of **features** shows optional parts of the crate: `+` ones are on, `-` ones
off.

**Step 2. Use it.**

```rust
// src/main.rs (picks at random)
fn main() {
    let drinks = ["espresso", "latte", "mocha", "tea"];
    let pick = rand::random_range(0..drinks.len());
    println!("Today's special: {}", drinks[pick]);
}
```

A crate you depend on is reached by its name, like your own library (lesson 7.1): `rand::` is the
root of the `rand` crate, and `random_range` is a public function there that returns a random number
in the range, here 0 to 3.

**Step 3. Run it a few times.** The first build downloads and compiles the dependencies, so it takes
longer. Then each run prints one drink, for example `Today's special: mocha`, and the next run may
print another.

**Step 4. Read the docs.** Open https://docs.rs/rand. Every public item of every version is
documented there; that's where `random_range` and its examples are described. For crates in your
project, `cargo doc --open` builds the same kind of documentation locally (lesson 11.2).

## Version requirements

> **Key idea:** `rand = "0.10.4"` means "**0.10.4 or any later compatible version**", not exactly
> 0.10.4.

Crates use **semantic versioning**: `MAJOR.MINOR.PATCH`. A version that might break code that uses
the crate gets a new major number; for crates still at `0.x`, the minor number plays that role.
Cargo's default requirement accepts every update that promises to be compatible:

| Requirement | Accepts |
|---|---|
| `"0.10.4"` | 0.10.4 and up, below 0.11.0 |
| `"1.2.3"` | 1.2.3 and up, below 2.0.0 |
| `"=1.2.3"` | exactly 1.2.3 |

So `cargo add` leaves room for bug-fix releases, but never jumps to a version that may break your code.

## Cargo.lock and cargo update

> **Key idea:** `Cargo.lock` **pins** the exact versions, so every build of your project uses the
> same code.

On the first build, Cargo picks the newest versions that meet the requirements and writes them into
`Cargo.lock`. After that, it uses those exact versions every time, on every computer, until you ask
for newer ones:

```bash
cargo update
```

`cargo update` moves every dependency to the newest version its requirement allows and rewrites
`Cargo.lock`. A new **major** version (or a new `0.x` minor version) still needs a change in
`Cargo.toml` by you, after reading what changed.

For a program like the till, commit `Cargo.lock` to version control: then the café's server builds
exactly what you tested.

## Publishing your own crate

The other direction exists too: `cargo publish` uploads a library to crates.io for others to use,
after you log in with a crates.io account. Publishing is permanent: a version can never be overwritten,
and its code can't be deleted except in certain circumstances. A broken version can be *yanked*, so
that new projects stop picking it while existing ones keep working. The Book's chapter 14.2 walks through it;
the café's code stays private.

## Common mistakes

- **Expecting an update when crates.io has a new version.** `Cargo.lock` keeps the old one until
  `cargo update`.
- **Editing `Cargo.lock` by hand.** Change `Cargo.toml` or run `cargo update`; Cargo writes the lock
  file.
- **Using a crate without adding it.** `rand::...` without a `[dependencies]` entry fails with an
  unresolved crate error.
- **Copying examples written for another version.** Check docs.rs for the version in your
  `Cargo.toml`; crates at `0.x` change between minor versions.

## Going further

- *The Rust Programming Language*, [Using a Crate to Get More Functionality](https://doc.rust-lang.org/book/ch02-00-guessing-game-tutorial.html#using-a-crate-to-get-more-functionality)
  and [Publishing a Crate to Crates.io](https://doc.rust-lang.org/book/ch14-02-publishing-to-crates-io.html)
- *The Cargo Book*, [Specifying Dependencies](https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html)
  and [`cargo add`](https://doc.rust-lang.org/cargo/commands/cargo-add.html)
- [docs.rs/rand](https://docs.rs/rand)

## Recap

- crates.io hosts public crates; docs.rs hosts their documentation.
- `cargo add name` adds a dependency to `Cargo.toml`; you then use it as `name::...`.
- `"0.10.4"` accepts compatible updates (below 0.11.0); `"1.2.3"` below 2.0.0.
- `Cargo.lock` pins exact versions; `cargo update` moves to the newest compatible ones.
- Published crate versions are permanent; they can be yanked, not deleted.

**You've organized the till into crates and modules, and can use other people's crates.** Next,
chapter 8 writes code that works for many types: generics, in lesson 8.1.
