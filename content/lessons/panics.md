---
slug: panics
title: "Panics"
topic: error-handling
kind: concept
summary: "What a panic is, what happens when a Rust program panics, how to get a backtrace, and when stopping the program is the right answer."
goal: "Trigger a panic with panic!, read its message and backtrace, recognise the panics already met, and decide when panicking is appropriate."
requires: [enums, vectors]
api: ["panic!", "RUST_BACKTRACE", ".unwrap()"]
tags: [panic, errors, backtrace, unwind]
related: [result-and-question-mark, unit-tests, release-profiles]
---
## Why you need it

> **Key idea:** a panic **stops** the program because it reached a state it can't safely continue
> from.

You've already met several crashes in this course: an index past the end of an array (lesson 2.3),
an integer overflow in a debug build (2.2 and 2.6), a word typed where `expect` wanted a number
(2.6). They all printed `panicked at` and ended the program. That is Rust's way of handling a
problem the code has no answer for.

Rust splits errors into two groups, and this chapter covers both:

- **Unrecoverable errors**, usually bugs: the program stops with a **panic**. This lesson.
- **Recoverable errors**, a normal part of life: a customer types "two" instead of 2. The code
  handles them with `Result` (lesson 6.2).

> **Panic:** stopping the current thread of the program, with a message, because something
> happened that the code can't handle.

## panic!

> **Key idea:** the `panic!` macro stops the program **on purpose**, with your message.

```rust
// src/main.rs
fn check_machine(cups: u32) {
    if cups == 0 {
        panic!("the coffee machine has no cups left");
    }
    println!("{cups} cups left");
}

fn main() {
    check_machine(3);
    check_machine(0);
    println!("This line never runs");
}
```

```text
3 cups left

thread 'main' (31652) panicked at src\main.rs:3:9:
the coffee machine has no cups left
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

The message names the thread (`main`; the number in brackets identifies it and changes every run,
and chapter 15 explains threads), the file, line and column of the `panic!`, then your text. The
last line never runs. The program ends with **exit code 101**, which scripts and other programs can
check (`echo $?` on macOS and Linux, `$LASTEXITCODE` in PowerShell).

## What happens during a panic

> **Key idea:** by default Rust **unwinds**: it cleans up every value on the way out.

When a panic happens, Rust walks back up through the functions that were running and drops their
values, freeing memory just as at the end of a normal scope. This is called **unwinding**. Then
the thread ends.

Unwinding takes some work and code. A program can instead **abort** right away and leave the
cleanup to the operating system. You choose that per build profile in `Cargo.toml` (lesson 12.1):

```toml
# Cargo.toml (part)
[profile.release]
panic = "abort"
```

For learning, keep the default.

## Backtraces

> **Key idea:** a **backtrace** lists the chain of function calls that led to the panic.

The note in the message tells you how to get one. On macOS and Linux:

```bash
RUST_BACKTRACE=1 cargo run
```

In PowerShell:

```powershell
$env:RUST_BACKTRACE=1; cargo run
```

```text
thread 'main' (35084) panicked at src\main.rs:3:9:
the coffee machine has no cups left
stack backtrace:
   0: std::panicking::panic_handler
             at /rustc/20ddd01716a87c0fcf06ae4752d85a4abc15bcdf/library/std\src\panicking.rs:676
   1: core::panicking::panic_fmt
             at /rustc/20ddd01716a87c0fcf06ae4752d85a4abc15bcdf/library/core\src\panicking.rs:80
   2: cafe::check_machine
             at .\src\main.rs:3
   3: cafe::main
             at .\src\main.rs:10
```

Read it from the top and look for **your own code**: entries 0 and 1 are inside Rust's standard
library. Entry 2 is `check_machine` at line 3 of `src/main.rs` (the `panic!`), called from `main` at
line 10. In a bigger program, that chain shows how the bad value got there. The file and line
numbers come from debug information, which `cargo build` and `cargo run` include unless you add
`--release`.

## Panics you've already met

| Cause | Message |
|---|---|
| index past the end | `index out of bounds: the len is 3 but the index is 5` |
| overflow in a debug build | `attempt to add with overflow` |
| `expect` on a failure | your message, then the error |
| `unwrap` on `None` | ``called `Option::unwrap()` on a `None` value`` |

`unwrap` is like `expect` without a message of your own: it gives the value inside `Some`, or panics
on `None`. With `let special: Option<&str> = None;`, `special.unwrap()` stops the program:

```text
thread 'main' (29928) panicked at src\main.rs:3:28:
called `Option::unwrap()` on a `None` value
```

Prefer `expect("...")` over `unwrap()`: your message says what you expected, which makes the panic
much easier to understand later.

## When to panic

> **Key idea:** panic for **bugs**, not for things that can **normally** go wrong.

| Situation | Panic? |
|---|---|
| a customer typed a word instead of a number | no: ask again (lesson 6.2) |
| a menu file is missing | no: report it and let the caller decide |
| a value breaks a rule your code depends on | yes: the program is in a state nobody planned for |
| a quick example or prototype | `expect` is fine; replace it later |
| a test that should fail (lesson 11.1) | yes, that's how tests fail |

The Rust Book's rule of thumb: when failure is **expected**, return a `Result` so the caller can
decide what to do. When continuing would be wrong or unsafe, because a promise in your code has been
broken, panic. A till that finds a negative number of cups in stock has a bug; carrying on would
only hide it.

> **You might think:** a panic is like an exception in other languages, to be caught and handled.
> **Actually:** panics are for **unrecoverable** errors. Rust's tool for errors you handle is
> `Result`, which the compiler makes you deal with.

## Common mistakes

- **Using `unwrap()` on input from users or files.** Bad input then crashes the program; handle it
  with `Result`.
- **`unwrap()` without a message.** Use `expect("what you expected")` so the panic explains itself.
- **Reading a backtrace from the bottom.** Start at the top and skip the standard library entries to
  find your own code.
- **Setting `panic = "abort"` and expecting cleanup.** With abort, values aren't dropped.

## Going further

- *The Rust Programming Language*, [Unrecoverable Errors with panic!](https://doc.rust-lang.org/book/ch09-01-unrecoverable-errors-with-panic.html)
  and [To panic! or Not to panic!](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html)
- *Standard library*, [`panic!`](https://doc.rust-lang.org/std/macro.panic.html)

## Recap

- A panic stops the program with a message: where it happened and why. The exit code is 101.
- `panic!("...")` panics on purpose; `unwrap` and `expect` panic on `None` (and on errors).
- By default Rust unwinds, dropping values on the way out; `panic = "abort"` skips that.
- `RUST_BACKTRACE=1` shows the chain of calls; look for your own functions.
- Panic for bugs and broken promises; return `Result` when failure is expected.

**You now know what a panic is and when it's the right answer.** Next, lesson 6.2 handles the errors
a program should survive, with `Result` and the `?` operator.
