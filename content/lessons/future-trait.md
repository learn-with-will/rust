---
slug: future-trait
title: "The Future trait"
topic: async
kind: concept
summary: "What .await does underneath: the Future trait, poll, Ready and Pending, Pin in plain words, streams of async values, and async functions in traits."
goal: "Read the Future trait, implement a small future by hand, explain poll and Pin in plain words, loop over async messages, and write async functions in a trait."
requires: [async-with-tokio, traits, box-and-deref]
api: ["Future", "Poll", "async fn in traits"]
tags: [async, futures, pin, poll, streams]
related: [futures-and-async-await, async-with-tokio, trait-objects]
---
## Why you need it

> **Key idea:** every future is a value with one method, **`poll`**: "are you finished yet?"

Lessons 16.1 and 16.2 used async code without looking inside. That's enough for most programs, but
error messages about `Pin`, `Send` futures or `poll` make sense only once you know what a future is.
This lesson opens the box, briefly.

## The Future trait

> **Key idea:** a runtime **polls** a future; it answers **`Ready(value)`** or **`Pending`**.

The standard library defines it like this:

```rust
pub trait Future {
    type Output;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>;
}

pub enum Poll<T> {
    Ready(T),
    Pending,
}
```

- `Output` is the type the future finally produces: `String` for `async fn brew(...) -> String`.
- `poll` tries to make progress. It returns `Poll::Ready(value)` when done, or `Poll::Pending` when it
  has to wait.
- `cx` carries a **waker**. A future that returns `Pending` arranges for the waker to be called when it
  can make progress again (a timer fires, data arrives); the runtime then polls it again.

That's the whole contract. `.await` is the compiler's way of writing "poll this, and while it's
`Pending`, pause this async function and let the runtime run something else".

## A future by hand

> **Key idea:** implementing `poll` is all it takes to make a type **awaitable**.

The examples use Tokio, with the same `Cargo.toml` as lesson 16.1:

```toml
# Cargo.toml
[package]
name = "cafe"
version = "0.1.0"
edition = "2024"

[dependencies]
tokio = { version = "1.54.1", features = ["full"] }
```

```rust
// src/main.rs
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

struct PriceLookup {
    cents: u32,
}

impl Future for PriceLookup {
    type Output = u32;

    fn poll(self: Pin<&mut Self>, _cx: &mut Context<'_>) -> Poll<u32> {
        Poll::Ready(self.cents)
    }
}

#[tokio::main]
async fn main() {
    let price = PriceLookup { cents: 350 }.await;
    println!("Latte: {price} cents");
}
```

```text
Latte: 350 cents
```

This future is ready the first time it's polled. Real ones, like Tokio's `sleep`, return `Pending` and
register the waker first. You'll rarely write `poll` yourself; `async fn` and `async` blocks generate it.
The compiler turns each async function into a type like this, whose `poll` resumes the code after the
last `.await` it paused at.

## Pin in plain words

> **Key idea:** **`Pin`** promises that a value **won't move** in memory anymore.

A future generated from an `async fn` holds the function's local variables between `.await`s, and some
of those can be references to other locals **inside the same future**. If the future were moved to
another place in memory, those references would point to the old place. So once polling has started, a
future must stay where it is. `Pin<&mut Self>` is a pointer that guarantees exactly that.

You meet `Pin` in practice when storing futures yourself, for example in a `Vec`: then they usually go
in `Pin<Box<...>>`, and `Box::pin(future)` creates one. `.await` and `tokio::spawn` handle pinning for
you.

## Streams: a sequence of async values

> **Key idea:** a **stream** is to a future what an iterator is to a single value.

The website sends orders one by one, over time. Each is an async value; together they're a sequence.
Tokio's channel shows the pattern: `recv().await` waits for the next message, and returns `None` when the
channel is closed.

```rust
// src/main.rs
use tokio::sync::mpsc;

#[tokio::main]
async fn main() {
    let (tx, mut rx) = mpsc::channel(10);
    tokio::spawn(async move {
        for order in ["latte", "tea", "mocha"] {
            tx.send(order).await.unwrap();
        }
    });
    while let Some(order) = rx.recv().await {
        println!("Website order: {order}");
    }
    println!("No more orders");
}
```

```text
Website order: latte
Website order: tea
Website order: mocha
No more orders
```

It's lesson 15.2's channel in async form. `channel(10)` holds at most 10 waiting messages, so a fast
sender pauses at `send(...).await` until there's room. The loop ends when the spawned task finishes and
drops `tx`. The Rust Book's chapter 17.4 covers streams in general; the standard library doesn't have a
`Stream` trait yet, so they come from crates such as `futures` and `tokio-stream`.

## Async functions in traits

> **Key idea:** since Rust 1.75, a trait can contain **`async fn`**.

```rust
// src/main.rs
trait Kitchen {
    async fn prepare(&self, order: &str) -> String;
}

struct CoffeeBar;

impl Kitchen for CoffeeBar {
    async fn prepare(&self, order: &str) -> String {
        format!("{order} from the coffee bar")
    }
}

#[tokio::main]
async fn main() {
    println!("{}", CoffeeBar.prepare("latte").await);
}
```

```text
latte from the coffee bar
```

Inside the trait, `async fn prepare` means "a method that returns some future". Each implementation
returns its own future type. One limit: callers can't require that future to be `Send` from this
signature alone, so traits meant for `tokio::spawn` across threads often write
`fn prepare(&self, order: &str) -> impl Future<Output = String> + Send` instead.

## Common mistakes

- **Calling `poll` yourself.** Let `.await` or the runtime do it; a hand-written poll loop wastes the
  processor and misses wakers.
- **Returning `Pending` without arranging a wake-up.** The runtime never polls the future again.
- **Fighting `Pin` errors by hand.** Use `Box::pin(...)` to store futures, or restructure with `async`
  blocks.
- **Looking for `Stream` in the standard library.** Use a channel's `recv().await` loop, or the
  `futures`/`tokio-stream` crates.

## Going further

- *The Rust Programming Language*, [Streams: Futures in Sequence](https://doc.rust-lang.org/book/ch17-04-streams.html)
  and [A Closer Look at the Traits for Async](https://doc.rust-lang.org/book/ch17-05-traits-for-async.html)
- *Standard library*, [`Future`](https://doc.rust-lang.org/std/future/trait.Future.html) and
  [`std::pin`](https://doc.rust-lang.org/std/pin/index.html)
- [Announcing Rust 1.75.0](https://blog.rust-lang.org/2023/12/28/Rust-1.75.0/) (async fn in traits)

## Recap

- `Future` has one method, `poll`, returning `Poll::Ready(value)` or `Poll::Pending`.
- A pending future arranges a wake-up through the waker in its `Context`; the runtime polls it again.
- `async fn` and `async` blocks generate futures; `.await` polls them and pauses while they're pending.
- `Pin` guarantees a future won't move once polling has started; `Box::pin` pins a future on the heap.
- Async channels give streams of values; traits may contain `async fn` since Rust 1.75.

**You've finished chapter 16: you know async Rust from `.await` down to `poll`.** Next, chapter 17
returns to traits: trait objects, in lesson 17.1.
