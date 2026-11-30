---
slug: rustfmt-and-clippy
title: "rustfmt and Clippy"
topic: tooling
kind: task
summary: "Keep the café's code tidy and idiomatic: cargo fmt formats it the standard way, cargo clippy points out mistakes and clumsy code, and attributes control lints."
goal: "Format code with cargo fmt, read and fix Clippy warnings, allow or expect a lint on purpose, and run both tools as a check."
requires: [workspaces, iterators, unit-tests]
api: ["cargo fmt", "cargo clippy", "#[expect(...)]"]
tags: [tooling, formatting, linting, clippy, rustfmt]
related: [workspaces, cafe-cli, installing-rust]
---
## Why you need it

> **Key idea:** two tools that come with Rust **format** your code and **review** it, in seconds.

Three people now work on the café's code. One indents with two spaces, one puts everything on one
line, and one writes `if x.len() == 0` where Rust has `x.is_empty()`. Code reviews turn into
arguments about style, and small mistakes slip through.

Both problems have standard tools, installed with Rust (lesson 1.2):

> **rustfmt:** formats Rust code in the one standard style, run with `cargo fmt`.
> **Clippy:** a collection of extra checks, called **lints**, that find common mistakes and code that
> could be simpler; run with `cargo clippy`.

## Try it

**Step 1. Format.** In a project, write this hard-to-read `src/main.rs`:

```rust
// src/main.rs
fn main(){
let prices=vec![350,280];
    let total:u32=prices.iter().sum();println!("{total}");}
```

Then run:

```bash
cargo fmt
```

It prints nothing and rewrites the file:

```rust
// src/main.rs
fn main() {
    let prices = vec![350, 280];
    let total: u32 = prices.iter().sum();
    println!("{total}");
}
```

`cargo fmt` formats every file in the package (or workspace). Because everyone gets the same layout,
diffs only show real changes. `cargo fmt --check` changes nothing and instead prints what it *would*
change, which suits automated checks.

**Step 2. Lint.** Replace `src/main.rs` with code that works but isn't idiomatic Rust:

```rust
// src/main.rs
fn is_empty_order(lines: &Vec<String>) -> bool {
    if lines.len() == 0 {
        return true;
    } else {
        return false;
    }
}

fn main() {
    let lines = vec![String::from("latte")];
    let names = ["espresso", "latte"];
    for i in 0..names.len() {
        println!("{}", names[i]);
    }
    println!("{}", is_empty_order(&lines));
}
```

```bash
cargo clippy
```

Clippy reports six warnings. Two of them:

```text
warning: writing `&Vec` instead of `&[_]` involves a new object where a slice will do
 --> src\main.rs:1:26
  |
1 | fn is_empty_order(lines: &Vec<String>) -> bool {
  |                          ^^^^^^^^^^^^
  |
  = help: for further information visit https://rust-lang.github.io/rust-clippy/rust-1.100.0/index.html#ptr_arg
  = note: `#[warn(clippy::ptr_arg)]` on by default
...
warning: length comparison to zero
 --> src\main.rs:2:8
  |
2 |     if lines.len() == 0 {
  |        ^^^^^^^^^^^^^^^^ help: using `is_empty` is clearer and more explicit: `lines.is_empty()`
...
warning: `cafe` (bin "cafe") generated 6 warnings (run `cargo clippy --fix --bin "cafe" -p cafe -- ` to apply 4 suggestions)
```

Each warning names its lint (`ptr_arg`, `len_zero`) and links to its explanation. The others: two
`needless_return` (a `return` on the last line), `needless_bool` (`if ... { true } else { false }`),
and `needless_range_loop` (counting `i` only to index the array). They are lessons you've already
learned: take slices (lesson 3.4), the last expression is the value (2.4), loop over the items (10.2).

**Step 3. Fix them.**

```rust
// src/main.rs
fn is_empty_order(lines: &[String]) -> bool {
    lines.is_empty()
}

fn main() {
    let lines = vec![String::from("latte")];
    let names = ["espresso", "latte"];
    for name in &names {
        println!("{name}");
    }
    println!("{}", is_empty_order(&lines));
}
```

```bash
cargo clippy
```

```text
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.13s
```

No warnings. `cargo clippy --fix` can apply many suggestions automatically, as the summary line
said; review what it changed.

## Lint levels

> **Key idea:** every lint has a **level**: `allow`, `warn`, `deny` or `forbid`.

Most Clippy lints warn by default. Sometimes your team has a reason to keep code a lint dislikes.
Say so in the code, on the one item, with `#[expect]`:

```rust
// src/main.rs
#[expect(clippy::needless_range_loop)]
fn print_menu(names: &[&str]) {
    for i in 0..names.len() {
        println!("{}", names[i]);
    }
}

fn main() {
    print_menu(&["latte", "tea"]);
}
```

```bash
cargo clippy
```

```text
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.13s
```

The lint fired and was expected, so nothing is reported. Now the code changes: the menu gets a
second array, prices, read with the same index:

```rust
// src/main.rs
#[expect(clippy::needless_range_loop)]
fn print_menu(names: &[&str], prices: &[u32]) {
    for i in 0..names.len() {
        println!("{} {}", names[i], prices[i]);
    }
}

fn main() {
    print_menu(&["latte", "tea"], &[350, 220]);
}
```

```bash
cargo clippy
```

```text
warning: this lint expectation is unfulfilled
 --> src\main.rs:1:10
  |
1 | #[expect(clippy::needless_range_loop)]
  |          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
  = note: `#[warn(unfulfilled_lint_expectations)]` on by default
```

With two arrays read by the same index, Clippy no longer suggests an iterator, so the expectation is
unfulfilled, and you're told to remove the attribute. That's the difference between the two ways to
make an exception:

- `#[allow(lint)]` silences a lint, and stays silent forever, even when it's no longer needed.
- `#[expect(lint)]` (stable since Rust 1.81) silences it too, but **warns when the lint stops
  firing**, so exceptions don't outlive their reason.

`deny` turns a warning into an error. In automated checks, `cargo clippy -- -D warnings` denies every
warning, so the check fails until the code is clean.

## In your editor

rust-analyzer (lesson 1.2) shows compiler errors as you type and can be set to run Clippy as well;
most editors can also run rustfmt every time a file is saved. Then you hardly ever run either tool by
hand.

## Common mistakes

- **Silencing lints with `allow` everywhere.** Read the explanation first; most lints point at real
  improvements.
- **`#![allow(...)]` for the whole crate.** Put the attribute on the one item that needs it.
- **Mixing formatting changes with real changes in one commit.** Run `cargo fmt` first, commit, then
  change code.
- **Treating Clippy as the compiler.** Clippy's suggestions are advice; code that compiles is valid
  Rust either way.

## Going further

- *The Rust Programming Language*, [Appendix D: Useful Development Tools](https://doc.rust-lang.org/book/appendix-04-useful-development-tools.html)
- [Clippy documentation](https://doc.rust-lang.org/clippy/) and its [list of lints](https://rust-lang.github.io/rust-clippy/)
- *The rustc book*, [Lint levels](https://doc.rust-lang.org/rustc/lints/levels.html)

## Recap

- `cargo fmt` formats all code in the standard style; `cargo fmt --check` only reports.
- `cargo clippy` runs extra lints; each warning names the lint and links to an explanation.
- Many Clippy warnings point back to idioms: slices, `is_empty`, iterators, last expressions.
- `#[allow]` and `#[expect]` (Rust 1.81+) make exceptions on one item; `-D warnings` makes warnings
  fail a check.

**You've finished chapter 12: the café's code is profiled, organized and tidy.** Next, chapter 13 talks
to the outside world: command-line arguments, files and exit codes, in lesson 13.1.
