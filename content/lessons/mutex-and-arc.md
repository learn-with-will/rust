---
slug: mutex-and-arc
title: "Mutex and Arc"
topic: concurrency
kind: concept
summary: "Share changing data between threads: Mutex<T> lets one thread in at a time, Arc<T> shares ownership; plus lock guards, poisoning, deadlocks and atomics."
goal: "Protect shared data with Mutex and lock, share it between threads with Arc, explain when the lock is released, and recognise deadlocks and atomic types."
requires: [threads, rc-and-weak, refcell]
api: ["Mutex::lock", "Arc::clone", "AtomicU32"]
tags: [mutex, arc, shared-state, atomics, threads]
related: [send-and-sync, channels, cafe-order-server]
---
## Why you need it

> **Key idea:** a **mutex** lets threads share data that changes, by letting **one thread at a time**
> touch it.

Every till sells croissants from the same display case. Channels (lesson 15.2) pass messages, but the
stock count is one number that every till must read and lower. If two tills read "12" at the same moment
and both write back "11", one sale disappears. Rust won't even let that code compile; this lesson shows
what it accepts instead.

> **Mutex:** short for *mutual exclusion*: a lock around data. A thread must **lock** the mutex to reach
> the data, and only one thread can hold the lock at a time.

## Mutex<T>

> **Key idea:** `lock()` returns a **guard** that gives access to the data and **releases** the lock
> when it's dropped.

```rust
// src/main.rs
use std::sync::Mutex;

fn main() {
    let stock = Mutex::new(12);
    {
        let mut croissants = stock.lock().unwrap();
        *croissants -= 1;
    }
    println!("{stock:?}");
}
```

```text
Mutex { data: 11, poisoned: false, .. }
```

In Rust the data lives **inside** the mutex (`Mutex<i32>` here), so there's no way to reach it without
locking. `lock()` waits until the lock is free, then returns a guard that acts like `&mut i32` through
`Deref` (lesson 14.1). When the guard goes out of scope at the `}`, its `Drop` (lesson 14.2) releases
the lock. You can't forget to unlock.

`lock()` returns a `Result` because of **poisoning**: if a thread panics while holding the lock, the
data may be half-changed, and later `lock()` calls return an `Err` to say so. `unwrap()` turns that into
a panic in the next thread too, which is usually the right reaction.

## Sharing a mutex with Arc

> **Key idea:** **`Arc<T>`** is the thread-safe `Rc`: several threads **own** the same mutex.

Each thread needs to own the mutex (lesson 15.1), but there's only one stock. Lesson 14.3's `Rc` gives
shared ownership, but only in one thread. Its thread-safe twin is `Arc`, "atomically reference
counted":

```rust
// src/main.rs
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let stock = Arc::new(Mutex::new(12));
    let mut handles = Vec::new();
    for _ in 0..10 {
        let stock = Arc::clone(&stock);
        handles.push(thread::spawn(move || {
            let mut left = stock.lock().unwrap();
            *left -= 1;
        }));
    }
    for handle in handles {
        handle.join().unwrap();
    }
    println!("Croissants left: {}", *stock.lock().unwrap());
}
```

```text
Croissants left: 2
```

Ten threads each sell one croissant; the result is always 2, never a lost sale. Each thread gets its own
`Arc` clone (moved in with `move`), all pointing to the same mutex. `Arc` costs a little more than `Rc`,
because its counter is updated in a way that is safe across threads; that's why Rust offers both.

`Arc<Mutex<T>>` is the multi-threaded version of `Rc<RefCell<T>>` from lesson 14.4: shared ownership
plus a way to change the data, with the access rules enforced while the program runs.

## Holding the lock

> **Key idea:** the lock is held as long as the **guard lives**, so keep that time short.

Other threads wait while one holds the lock. Doing slow work while holding the guard (printing a
receipt, waiting for a network request) makes every till wait too. Take what you need, let the guard go,
then do the slow work.

A worse problem is a **deadlock**: thread A holds lock 1 and waits for lock 2, while thread B holds lock
2 and waits for lock 1. Both wait forever. Rust's compiler doesn't detect deadlocks; the usual defence is
to always take several locks in the same order.

> **You might think:** Rust's compiler prevents every concurrency bug.
> **Actually:** it prevents **data races** (lesson 15.4), but deadlocks and logic mistakes in the order
> of events are still possible.

## Atomic types

> **Key idea:** for a single number or flag, an **atomic** type needs no lock at all.

```rust
// src/main.rs
use std::sync::Arc;
use std::sync::atomic::{AtomicU32, Ordering};
use std::thread;

fn main() {
    let served = Arc::new(AtomicU32::new(0));
    let mut handles = Vec::new();
    for _ in 0..4 {
        let served = Arc::clone(&served);
        handles.push(thread::spawn(move || {
            served.fetch_add(1, Ordering::SeqCst);
        }));
    }
    for handle in handles {
        handle.join().unwrap();
    }
    println!("Customers served: {}", served.load(Ordering::SeqCst));
}
```

```text
Customers served: 4
```

Types in `std::sync::atomic` change their value in one indivisible step, which the processor supports
directly. `fetch_add` adds and returns the old value. The `Ordering` argument controls how the change is
seen by other threads; `SeqCst` is the strictest and simplest choice. The standard library
documentation explains the weaker orderings and when they're allowed.

## Common mistakes

- **Holding a guard across slow work.** Other threads wait; drop the guard first.
- **Locking the same mutex twice in one thread.** The second `lock()` waits for the first, forever, or
  panics (the documentation leaves it open which).
- **Taking several locks in different orders in different threads.** That's how deadlocks happen.
- **Using `Rc<RefCell<T>>` across threads.** It doesn't compile; use `Arc<Mutex<T>>` (lesson 15.4 says
  why).

## Going further

- *The Rust Programming Language*, [Shared-State Concurrency](https://doc.rust-lang.org/book/ch16-03-shared-state.html)
- *Standard library*, [`Mutex`](https://doc.rust-lang.org/std/sync/struct.Mutex.html),
  [`Arc`](https://doc.rust-lang.org/std/sync/struct.Arc.html) and
  [`std::sync::atomic`](https://doc.rust-lang.org/std/sync/atomic/index.html)

## Recap

- `Mutex<T>` holds data behind a lock; `lock()` returns a guard that releases the lock when dropped.
- `lock()` returns `Err` if a thread panicked while holding the lock (poisoning).
- `Arc<T>` shares ownership across threads; `Arc<Mutex<T>>` shares changeable data.
- Keep guards short-lived; take several locks in one fixed order to avoid deadlocks.
- Atomic types like `AtomicU32` handle single counters and flags without a lock.

**You now know how threads share changing data safely.** Next, lesson 15.4 explains how the compiler
knows which types may cross threads: `Send` and `Sync`.
