---
slug: async-with-tokio
title: "Async with Tokio"
topic: async
kind: task
summary: "Put Tokio to work for the café: spawn tasks for web orders, collect their results, give up after a timeout, and keep blocking work off the async threads."
goal: "Spawn tasks with tokio::spawn and await their JoinHandles, move data into tasks, limit a wait with timeout, and run blocking work with spawn_blocking."
requires: [futures-and-async-await, threads]
api: ["tokio::spawn", "tokio::time::timeout", "spawn_blocking"]
tags: [async, tokio, tasks, timeout]
related: [futures-and-async-await, threads, cafe-order-server]
---
## Why you need it

> **Key idea:** a **task** is a future the runtime runs **on its own**, like a lightweight thread.

`join!` (lesson 16.1) waits for a fixed handful of futures written side by side. The café's website
sends orders one after another, an unknown number of them, and each should be handled independently
while new ones keep arriving. Some steps may hang (a supplier that never replies), and some aren't
waiting at all but computing. Tokio has a tool for each case.

> **Task:** a future handed to the runtime with `tokio::spawn`. The runtime drives it alongside all
> other tasks, possibly on several threads, and gives back a handle to await its result.

All examples use the same `Cargo.toml` as lesson 16.1:

```toml
# Cargo.toml
[package]
name = "cafe"
version = "0.1.0"
edition = "2024"

[dependencies]
tokio = { version = "1.54.1", features = ["full"] }
```

## Try it

**Step 1. One task per order.**

```rust
// src/main.rs
use std::time::Duration;
use tokio::time::sleep;

async fn prepare(order: String) -> String {
    sleep(Duration::from_millis(100)).await;
    format!("{order} done")
}

#[tokio::main]
async fn main() {
    let mut handles = Vec::new();
    for order in ["latte", "tea", "mocha"] {
        handles.push(tokio::spawn(prepare(order.to_string())));
    }
    for handle in handles {
        let result = handle.await.unwrap();
        println!("{result}");
    }
}
```

```text
latte done
tea done
mocha done
```

`tokio::spawn` starts the future straight away, unlike a plain future (lesson 16.1), and returns a
`JoinHandle`. Awaiting the handle gives a `Result`, `Err` if the task panicked, hence `unwrap()`. The
three orders are prepared at the same time, so the whole program takes about 0.1 s; the results print in
the order the handles are awaited.

**Step 2. Tasks must own their data.** Like a thread (lesson 15.1), a spawned task may outlive the code
that started it:

```rust
// src/main.rs
#[tokio::main]
async fn main() {
    let order = String::from("latte");
    let handle = tokio::spawn(async {
        println!("Preparing {order}");
    });
    handle.await.unwrap();
}
```

```text
error[E0373]: async block may outlive the current function, but it borrows `order`, which is owned by the current function
 --> src\main.rs:4:31
  |
4 |     let handle = tokio::spawn(async {
  |                               ^^^^^ may outlive borrowed value `order`
5 |         println!("Preparing {order}");
  |                              ----- `order` is borrowed here
  |
  = note: async blocks are not executed immediately and must either take a reference or ownership of outside variables they use
```

`async { ... }` is an **async block**: an anonymous future, the way a closure is an anonymous function.
Write `async move { ... }` and the block takes ownership of `order`, as the compiler suggests. Tokio's
multi-threaded runtime may also move a task to another thread, so a spawned future must be `Send`
(lesson 15.4): `Rc` inside a spawned task doesn't compile either.

**Step 3. Don't wait forever.** The croissant supplier sometimes doesn't answer:

```rust
// src/main.rs
use std::time::Duration;
use tokio::time::{sleep, timeout};

async fn supplier_reply() -> &'static str {
    sleep(Duration::from_millis(500)).await;
    "50 croissants tomorrow"
}

#[tokio::main]
async fn main() {
    match timeout(Duration::from_millis(200), supplier_reply()).await {
        Ok(reply) => println!("Supplier: {reply}"),
        Err(error) => println!("No answer: {error}"),
    }
}
```

```text
No answer: deadline has elapsed
```

`timeout(duration, future)` returns `Ok(result)` if the future finishes in time, and `Err` otherwise.
When time runs out, the inner future is dropped, which cancels it: in async Rust, dropping a future is
how work is stopped.

**Step 4. Blocking work goes elsewhere.**

```rust
// src/main.rs
use tokio::task::spawn_blocking;

#[tokio::main]
async fn main() {
    let total = spawn_blocking(|| (1..=1_000_000u64).sum::<u64>()).await.unwrap();
    println!("Year-end check: {total}");
}
```

```text
Year-end check: 500000500000
```

A long calculation (or a blocking library call, such as `std::fs` or `std::thread::sleep`) never pauses
at an `.await`, so it holds its thread the whole time, and every task waiting to run on that thread waits
too. `spawn_blocking` runs the closure on a separate pool of threads meant for blocking work, and
returns a handle you can await. That's how threads and async work together.

## Tasks and threads

- A **thread** is started with `thread::spawn`, run by the operating system, and suits computing.
- A **Tokio task** is started with `tokio::spawn`, run by the runtime, and suits waiting.

Tasks are cheap enough to start one per web order, by the thousand. Each thread needs its own memory
and the operating system's attention. The Book's advice from lesson 16.1 still holds: async for waiting,
threads (or `spawn_blocking`) for computing.

## Common mistakes

- **Borrowing locals in `tokio::spawn`.** Use `async move`.
- **Blocking inside a task.** `std::thread::sleep`, heavy loops or blocking I/O stall other tasks; use
  Tokio's async versions or `spawn_blocking`.
- **Forgetting to await a `JoinHandle`.** If `main` ends first, the runtime shuts down and unfinished
  tasks are dropped.
- **Using `Rc` or `RefCell` in spawned tasks.** Tasks may move between threads; use `Arc` and Tokio's or
  the standard library's synchronization types.

## Going further

- [Tokio tutorial: Spawning](https://tokio.rs/tokio/tutorial/spawning)
- docs.rs: [`tokio::spawn`](https://docs.rs/tokio/1.54.1/tokio/task/fn.spawn.html),
  [`tokio::time::timeout`](https://docs.rs/tokio/1.54.1/tokio/time/fn.timeout.html) and
  [`spawn_blocking`](https://docs.rs/tokio/1.54.1/tokio/task/fn.spawn_blocking.html)
- *The Rust Programming Language*, [Applying Concurrency with Async](https://doc.rust-lang.org/book/ch17-02-concurrency-with-async.html)

## Recap

- `tokio::spawn` runs a future as a task right away; awaiting its `JoinHandle` gives a `Result`.
- Spawned futures must own their data (`async move`) and be `Send`.
- `timeout` gives up after a duration and cancels the future by dropping it.
- Blocking work belongs in `spawn_blocking`, never directly in a task.

**You now know how to run many async jobs with Tokio.** Next, lesson 16.3 opens up what `.await`
does underneath: the `Future` trait.
