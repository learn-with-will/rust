---
slug: send-and-sync
title: "Send and Sync"
topic: concurrency
kind: concept
summary: "How the compiler knows which types may cross threads: Send and Sync, why Rc is refused and Arc accepted, and what the no-data-races promise covers."
goal: "Explain Send and Sync, read the cannot-be-sent-between-threads error, name the usual thread-safe replacements, and tell a data race from a race condition."
requires: [mutex-and-arc, rc-and-weak, refcell]
api: ["Send", "Sync", "Arc<Mutex<T>>"]
tags: [send, sync, marker-traits, thread-safety, data-races]
related: [mutex-and-arc, threads, unsafe-rust]
---
## Why you need it

> **Key idea:** two **marker traits** tell the compiler which types are safe to use across threads.

Lessons 15.1 to 15.3 kept saying "`Rc` doesn't work with threads, use `Arc`". Nothing in `thread::spawn`
mentions `Rc`. So how does the compiler know? The answer explains how Rust prevents a whole class of
concurrency bugs before the program ever runs, and what it doesn't prevent.

## An Rc sent to a thread

```rust
// src/main.rs
use std::rc::Rc;
use std::thread;

fn main() {
    let menu = Rc::new(vec!["latte", "tea"]);
    let shared = Rc::clone(&menu);
    let handle = thread::spawn(move || {
        println!("{shared:?}");
    });
    handle.join().unwrap();
}
```

```text
error[E0277]: `Rc<Vec<&str>>` cannot be sent between threads safely
 --> src\main.rs:7:32
  |
7 |       let handle = thread::spawn(move || {
  |                    ------------- ^------
  |                    |             |
  |  __________________|_____________within this `{closure@src\main.rs:7:32: 7:39}`
  | |                  |
  | |                  required by a bound introduced by this call
8 | |         println!("{shared:?}");
9 | |     });
  | |_____^ `Rc<Vec<&str>>` cannot be sent between threads safely
  |
  = help: within `{closure@src\main.rs:7:32: 7:39}`, the trait `Send` is not implemented for `Rc<Vec<&str>>`
```

The key line is the `help:`: the trait `Send` is not implemented for `Rc`. `thread::spawn` has a trait
bound (lesson 8.3) requiring that the closure and everything it captures implement `Send`.

## Send

> **Key idea:** a type is **`Send`** if its values may be **moved** to another thread.

Almost every type is `Send`: numbers, `String`, `Vec<T>` (if `T` is), your own structs made of `Send`
fields. `Rc<T>` isn't, and the reason is its counter. If two threads each held a clone of the same
`Rc`, both could update the count at the same moment with ordinary, unsynchronized writes; an update
could be lost, and the value freed while still in use, or never. `Arc` uses atomic operations for its
counter (lesson 15.3), so it is `Send`; that extra care is the small cost you pay for it.

Replace `Rc` with `Arc` in the example above and it compiles and prints `["latte", "tea"]`.

## Sync

> **Key idea:** a type is **`Sync`** if **references** to it may be shared between threads.

More precisely, `T` is `Sync` when `&T` is `Send`: several threads can hold `&T` at the same time.
Plain data is `Sync`. `RefCell<T>` and `Cell<T>` are **not**: their borrow tracking (lesson 14.4) isn't
made for threads, so two threads changing a `RefCell` through `&` references could break it. `Mutex<T>`
is `Sync` (for `T: Send`): its lock does the tracking safely across threads. Hence the pairs:

| One thread | Several threads |
|---|---|
| `Rc<T>` | `Arc<T>` |
| `RefCell<T>` | `Mutex<T>` (or `RwLock<T>`) |
| `Cell<u32>` | `AtomicU32` |
| `Rc<RefCell<T>>` | `Arc<Mutex<T>>` |

## Marker traits

> **Key idea:** `Send` and `Sync` have **no methods**; they mark a property, and the compiler works them
> out **automatically**.

You never write `impl Send for MenuItem`. A struct or enum is `Send` if all its fields are `Send`, and
`Sync` if all are `Sync`; the compiler checks this for every type. That's why a struct holding an `Rc`
can't go to another thread either, wherever it is used. Implementing them by hand is possible only as
`unsafe impl` (lesson 18.4), a promise the compiler can't check, needed only when writing new low-level
concurrency types.

## What Rust guarantees

> **Key idea:** safe Rust has **no data races**, but it can still have **race conditions** and deadlocks.

The *Rustonomicon*, Rust's official book on unsafe code, defines a **data race** as two or more threads
accessing the same memory at the same time, at least one of them writing, at least one of them
unsynchronized. Safe Rust makes data races impossible: the ownership rules forbid sharing mutable
access, and `Send`/`Sync` close the gaps that interior mutability opens.

A **race condition** is broader: a result that depends on the timing of threads. Two tills that each
check "is there a croissant left?" and then, in a separate lock, take one, can both pass the check for
the last croissant. No memory is corrupted, yet the logic is wrong. The fix is design: check and take
inside **one** lock. The Rustonomicon states plainly that Rust does not prevent general race conditions,
and lesson 15.3 showed that deadlocks remain possible too.

> **You might think:** if it compiles, a multi-threaded Rust program can't have concurrency bugs.
> **Actually:** it can't have **data races**. Timing-dependent logic and deadlocks are still yours to
> avoid.

## Common mistakes

- **Wrapping an `Rc` in a `Mutex` to send it.** `Mutex<Rc<T>>` still isn't the answer; use `Arc`.
- **Trying to share `RefCell` between threads.** Use `Mutex` or `RwLock`.
- **Writing `unsafe impl Send` to silence the error.** That promises something the compiler can't check;
  use thread-safe types instead.
- **Checking and acting in two separate locks.** Another thread can get in between; do both under one
  lock.

## Going further

- *The Rust Programming Language*, [Extensible Concurrency with Send and Sync](https://doc.rust-lang.org/book/ch16-04-extensible-concurrency-sync-and-send.html)
- *The Rustonomicon*, [Data Races and Race Conditions](https://doc.rust-lang.org/nomicon/races.html)
  and [Send and Sync](https://doc.rust-lang.org/nomicon/send-and-sync.html)

## Recap

- `Send`: values may move to another thread. `Sync`: references may be shared between threads.
- `Rc`, `RefCell` and `Cell` aren't thread-safe; use `Arc`, `Mutex` and atomics.
- Both traits are worked out automatically from a type's fields.
- Safe Rust prevents data races, not race conditions or deadlocks.

**You've finished chapter 15: the café can work on several things at once, safely.** Next, chapter 16
waits for many things without a thread for each: async, in lesson 16.1.
