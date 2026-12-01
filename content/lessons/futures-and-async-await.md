---
slug: futures-and-async-await
title: "Futures and async/await"
topic: async
kind: concept
summary: "Wait for many things without a thread each: async fn and .await, lazy futures, why Rust needs a runtime such as Tokio, and concurrency vs. parallelism."
goal: "Write async functions and await them, explain why futures are lazy, set up the Tokio runtime with #[tokio::main], and run futures concurrently with join!."
requires: [threads, closures, trait-bounds]
api: ["async fn", ".await", "#[tokio::main]"]
tags: [async, await, futures, tokio, concurrency]
related: [async-with-tokio, future-trait, threads]
---
## Why you need it

> **Key idea:** **async** code waits for many slow things at once **without a thread for each**.

The café takes orders from its website too. Each web order spends most of its time *waiting*: for the
network, for the payment service, for the coffee machine to report "done". With threads (chapter 15),
every waiting order would hold a whole thread, and a busy evening could need thousands of them. Async
lets one thread switch to another order whenever the current one has to wait.

> **Async:** a way to write code that can **pause** while it waits, so that other work runs in the
> meantime, and later **resume** where it left off.

## async fn and .await

> **Key idea:** an `async fn` returns a **future**; `.await` waits for the future's result.

Rust's standard library has the syntax but no machinery to run it. Writing an async `main` with
nothing else fails:

```rust
// src/main.rs
async fn brew(drink: &str) -> String {
    format!("{drink} ready")
}

async fn main() {
    let cup = brew("latte").await;
    println!("{cup}");
}
```

```text
error[E0752]: `main` function is not allowed to be `async`
 --> src\main.rs:5:1
  |
5 | async fn main() {
  | ^^^^^^^^^^^^^^^ `main` function is not allowed to be `async`
```

> **Future:** a value that represents work that will finish later. It does nothing on its own; a
> **runtime** drives it forward until it produces its result.

The Rust Book says it plainly: most languages that support async bundle a runtime, but Rust does not.
You choose one as a crate. **Tokio** is the most widely used, and this course uses it. Add it with
`cargo add tokio --features full`, which writes:

```toml
# Cargo.toml
[package]
name = "cafe"
version = "0.1.0"
edition = "2024"

[dependencies]
tokio = { version = "1.54.1", features = ["full"] }
```

`full` switches on all of Tokio's parts (timers, networking, the multi-threaded scheduler, ...). Real
projects often pick only the features they need.

## A first async program

```rust
// src/main.rs
use std::time::{Duration, Instant};
use tokio::time::sleep;

async fn brew(drink: &str, tenths: u64) -> String {
    sleep(Duration::from_millis(tenths * 100)).await;
    format!("{drink} ready")
}

#[tokio::main]
async fn main() {
    let start = Instant::now();
    let latte = brew("latte", 3).await;
    let tea = brew("tea", 2).await;
    println!("{latte}, {tea} after {:.1}s", start.elapsed().as_secs_f64());
}
```

```text
latte ready, tea ready after 0.5s
```

- `#[tokio::main]` is an attribute macro (lesson 18.3): it wraps `main` in code that starts Tokio's
  runtime and runs the async body on it.
- `tokio::time::sleep` waits **asynchronously**: while this future waits, the runtime can run others.
  (`std::thread::sleep` would block the whole thread; never use it in async code.)
- Each `.await` waits for its future before going on. So the latte takes 0.3 s and **then** the tea 0.2
  s: 0.5 s in total. That's no better than ordinary code yet.

## Futures are lazy

> **Key idea:** calling an `async fn` **only creates** the future; nothing runs until it's awaited.

Add one line before the first `brew`:

```rust
// src/main.rs
use std::time::{Duration, Instant};
use tokio::time::sleep;

async fn brew(drink: &str, tenths: u64) -> String {
    sleep(Duration::from_millis(tenths * 100)).await;
    format!("{drink} ready")
}

#[tokio::main]
async fn main() {
    let start = Instant::now();
    brew("espresso", 1);
    let latte = brew("latte", 3).await;
    println!("{latte} after {:.1}s", start.elapsed().as_secs_f64());
}
```

```text
warning: unused implementer of `Future` that must be used
  --> src\main.rs:12:5
   |
12 |     brew("espresso", 1);
   |     ^^^^^^^^^^^^^^^^^^^
   |
   = note: futures do nothing unless you `.await` or poll them
```

The espresso is never made. Like iterators (lesson 10.2), futures are **lazy**, and the compiler warns
when one is created and thrown away.

> **You might think:** calling an async function starts it in the background, like a thread.
> **Actually:** it only builds a future. Work starts when the future is awaited (or handed to the
> runtime with `tokio::spawn`, lesson 16.2).

## Waiting for several futures at once

> **Key idea:** **`tokio::join!`** awaits several futures **concurrently** and returns all their results.

```rust
// src/main.rs
use std::time::{Duration, Instant};
use tokio::time::sleep;

async fn brew(drink: &str, tenths: u64) -> String {
    sleep(Duration::from_millis(tenths * 100)).await;
    format!("{drink} ready")
}

#[tokio::main]
async fn main() {
    let start = Instant::now();
    let (latte, tea) = tokio::join!(brew("latte", 3), brew("tea", 2));
    println!("{latte}, {tea} after {:.1}s", start.elapsed().as_secs_f64());
}
```

```text
latte ready, tea ready after 0.3s
```

Both drinks wait **at the same time**, so the total is the longest wait, 0.3 s, not the sum. While the
latte's future is paused in `sleep`, the runtime moves on to the tea's. (The exact times on your computer
may be a little longer.)

## Concurrency and parallelism

> **Key idea:** **concurrency** is handling several things that overlap in time; **parallelism** is
> doing several things at the very same instant.

`join!` here is concurrent but not necessarily parallel: one thread can switch between the two waiting
futures. Threads (chapter 15) can run truly in parallel on several cores. The Rust Book's rule of thumb:
work that mostly **waits** (network, files, timers) suits async; work that mostly **computes** suits
threads; and the two can be combined, which lesson 16.2 shows.

## Common mistakes

- **Forgetting `.await`.** The future is never run; read the "unused implementer of `Future`" warning.
- **`std::thread::sleep` in async code.** It blocks the thread for every task on it; use
  `tokio::time::sleep`.
- **An async `main` without a runtime.** Error E0752; add Tokio and `#[tokio::main]`.
- **`.await` in a non-async function.** `.await` is only allowed inside `async fn` and `async` blocks.

## Going further

- *The Rust Programming Language*, [Futures and the Async Syntax](https://doc.rust-lang.org/book/ch17-01-futures-and-syntax.html)
  and [Futures, Tasks, and Threads](https://doc.rust-lang.org/book/ch17-06-futures-tasks-threads.html)
  (the Book uses its own small crate, `trpl`, built on Tokio)
- *Asynchronous Programming in Rust* (the Async Book), [rust-lang.github.io/async-book](https://rust-lang.github.io/async-book/)
- [Tokio tutorial](https://tokio.rs/tokio/tutorial)

## Recap

- An `async fn` returns a future; `.await` waits for its result.
- Futures are lazy: nothing runs until they're awaited, and unused futures cause a warning.
- Rust has no built-in runtime; Tokio provides one through `#[tokio::main]`.
- `tokio::join!` runs several futures concurrently: the total time is the longest, not the sum.
- Async suits waiting; threads suit computing; both can be combined.

**You now know what async code is and how futures run.** Next, lesson 16.2 spawns tasks, sets timeouts
and mixes async with blocking work.
