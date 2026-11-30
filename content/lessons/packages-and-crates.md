---
slug: packages-and-crates
title: "Packages and crates"
topic: packages-and-modules
kind: concept
summary: "What a crate and a package are: binary and library crates, crate roots, using your own library from main.rs, and several programs in one package."
goal: "Explain crates, packages and crate roots, split code into src/lib.rs and src/main.rs, call the library with pub, and run extra binaries from src/bin."
requires: [cafe-till, functions]
api: ["src/lib.rs", "pub fn", "cargo run --bin"]
tags: [crates, packages, library, binary, cargo]
related: [modules-and-privacy, workspaces, integration-and-doc-tests]
---
## Why you need it

> **Key idea:** a **library** holds the till's logic; small **programs** use it.

The café till from lesson 6.3 is one file of 160 lines. Everything is mixed together: the menu,
prices and stock rules sit next to `read_line` and `println!`. Now the café wants more than one
program: the till at the counter, a command-line tool for the manager (lesson 13.2), and later a
web server (chapter 20). All three need the same prices and the same rules.

Copying the code into each program would mean three places to fix every bug. Rust's answer is to
put the shared logic in a **library crate** that every program uses.

## Crates

> **Key idea:** a **crate** is what the compiler builds in one go: a program or a library.

> **Crate:** the smallest unit of code the Rust compiler handles at once. A **binary crate** builds a
> program you can run and has a `main` function. A **library crate** has no `main`; it provides code
> for other crates to use.

Every crate starts from one file, its **crate root**. Cargo follows a simple rule:

| File | Crate root of |
|---|---|
| `src/main.rs` | the binary crate, named after the package |
| `src/lib.rs` | the library crate, named after the package |
| `src/bin/name.rs` | an extra binary crate called `name` |

Everything you wrote so far was a binary crate, with `src/main.rs` as its root.

## Packages

> **Key idea:** a **package** is a folder with a `Cargo.toml` that builds one or more crates.

> **Package:** what `cargo new` creates: a `Cargo.toml` and the crates it describes. A package can
> have **at most one** library crate and **any number** of binary crates, but at least one crate.

`cargo new cafe` made a package with one binary crate. `cargo new --lib cafe-core` makes one with
a library crate instead; its `src/lib.rs` starts with an example function and a test (chapter 11).
A package can also have both, which is what the café needs.

## A library and a program

> **Key idea:** the binary uses its own package's library **by the package's name**.

In a package called `cafe`, add a `src/lib.rs` next to `src/main.rs`:

```rust
// src/lib.rs
fn total_cents(prices: &[u32]) -> u32 {
    let mut total = 0;
    for price in prices {
        total += price;
    }
    total
}
```

```rust
// src/main.rs
fn main() {
    let total = cafe::total_cents(&[350, 280]);
    println!("Total: {total} cents");
}
```

```text
warning: function `total_cents` is never used
 --> src\lib.rs:1:4
  |
1 | fn total_cents(prices: &[u32]) -> u32 {
  |    ^^^^^^^^^^^

error[E0603]: function `total_cents` is private
 --> src\main.rs:2:23
  |
2 |     let total = cafe::total_cents(&[350, 280]);
  |                       ^^^^^^^^^^^ private function
```

`cafe::total_cents` names the function `total_cents` in the crate `cafe`, the library. The binary
and the library are two separate crates, and everything in a crate is **private** unless marked
otherwise. The warning says the same from the library's side: nothing *inside* the library uses the
function, and nothing outside may. Add `pub` ("public") to make the function usable from outside:

```rust
// src/lib.rs
pub fn total_cents(prices: &[u32]) -> u32 {
    let mut total = 0;
    for price in prices {
        total += price;
    }
    total
}
```

```text
Total: 630 cents
```

Lesson 7.2 covers privacy in detail. The point here: `main.rs` now only handles the outside world
(printing), and `lib.rs` holds the logic. Tests can check the library directly, without typing at a
keyboard (lesson 11.2).

## More than one program

> **Key idea:** each file in **`src/bin`** is an extra program, run with `cargo run --bin name`.

The manager wants a quick receipt printer that uses the same library:

```rust
// src/bin/receipt.rs
fn main() {
    println!("Receipt total: {} cents", cafe::total_cents(&[250, 220]));
}
```

```bash
cargo run --bin receipt
```

```text
Receipt total: 470 cents
```

Now the package has two binaries, `cafe` and `receipt`, so a plain `cargo run` no longer knows which
one you mean:

```bash
cargo run
```

```text
error: `cargo run` could not determine which binary to run. Use the `--bin` option to specify a binary, or the `default-run` manifest key.
available binaries: cafe, receipt
```

`cargo run --bin cafe` runs the till. (`default-run = "cafe"` in the `[package]` section of
`Cargo.toml` makes it the default.)

```sequence
@steps
actor main: src/main.rs | binary crate @neutral
actor lib: src/lib.rs | library crate @primary
actor bin: src/bin/receipt.rs | binary crate @amber
main -> lib: cafe::total_cents
= The till program calls the library by the package's name.
bin -> lib: cafe::total_cents
= The receipt program uses the very same function: one place to fix a bug.
note lib: only pub items are visible
= Everything else in the library stays private to it.
```

## Common mistakes

- **Forgetting `pub`.** Error E0603 says the function is private; add `pub` in the library.
- **Writing `crate::` from `main.rs` to reach the library.** Inside the binary, `crate` means the
  binary itself; the library is reached by the package's name, `cafe::`.
- **Two `main` functions in one crate.** Each binary needs its own file: `src/main.rs` or
  `src/bin/name.rs`.
- **A dash in the package name.** A package called `cafe-core` is used in code as `cafe_core`,
  because `-` isn't allowed in Rust names.

## Going further

- *The Rust Programming Language*, [Packages and Crates](https://doc.rust-lang.org/book/ch07-01-packages-and-crates.html)
- *The Cargo Book*, [Package Layout](https://doc.rust-lang.org/cargo/guide/project-layout.html)
  and [Cargo Targets](https://doc.rust-lang.org/cargo/reference/cargo-targets.html)

## Recap

- A crate is what the compiler builds at once: a binary (with `main`) or a library (without).
- A package has a `Cargo.toml`, at most one library crate and any number of binary crates.
- `src/main.rs`, `src/lib.rs` and `src/bin/*.rs` are crate roots by convention.
- The binary calls its package's library as `package_name::item`, and only `pub` items are visible.
- With several binaries, choose one with `cargo run --bin name`.

**You now know how a Rust package is put together.** Next, lesson 7.2 organizes the library inside
with modules and decides what is public.
