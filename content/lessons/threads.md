---
slug: threads
title: "Threads"
topic: concurrency
kind: concept
summary: "Run code at the same time with thread::spawn: joining threads, moving data into them, getting results back, and scoped threads that borrow local data."
goal: "Start threads with thread::spawn, wait for them with join, move data in with move, return results, and borrow local data with thread::scope."
requires: [closures, ownership, lifetime-elision]
api: ["thread::spawn", "JoinHandle::join", "thread::scope"]
tags: [threads, concurrency, move, join]
related: [channels, mutex-and-arc, send-and-sync]
---
## Why you need it

> **Key idea:** a **thread** is a separate line of work inside one program, running **at the same
> time** as the others.

At lunchtime one barista can't keep up, so a second one starts: both make drinks at the same time.
Programs face the same choice. The café's order server (chapter 20) must answer several customers
at once, and a slow request shouldn't make everyone else wait. Threads let one program do several
things at the same time, on several processor cores when the computer has them.

> **Thread:** an independent sequence of instructions within a program. Every program starts with one,
> the main thread; it can start more.

Running code at the same time brings classic problems: two threads changing the same data, threads
waiting for each other forever. Rust's ownership and type system catch many of these mistakes while
compiling. The Rust Book calls this **fearless concurrency**. This chapter shows how.

## Starting a thread

> **Key idea:** `thread::spawn` runs a **closure** on a new thread; `join` **waits** for it to finish.

```rust
// src/main.rs
use std::thread;
use std::time::Duration;

fn main() {
    let handle = thread::spawn(|| {
        for cup in 1..=3 {
            println!("Barista 2: cup {cup}");
            thread::sleep(Duration::from_millis(1));
        }
    });
    for cup in 1..=3 {
        println!("Barista 1: cup {cup}");
        thread::sleep(Duration::from_millis(1));
    }
    handle.join().unwrap();
    println!("All cups ready");
}
```

```text
Barista 1: cup 1
Barista 2: cup 1
Barista 2: cup 2
Barista 1: cup 2
Barista 1: cup 3
Barista 2: cup 3
All cups ready
```

Run it a few times: the lines of the two baristas come out in **different orders**. The operating
system decides when each thread runs, and that differs from run to run. Only "All cups ready" is always
last, because `handle.join()` waits until the spawned thread has finished.

- `thread::spawn` takes a closure (lesson 10.1) and returns a `JoinHandle`.
- `join()` returns a `Result`: `Err` if the thread panicked. `unwrap()` passes that panic on.
- `thread::sleep` pauses the current thread, here for one millisecond, so the two take turns visibly.

If `main` ends without `join`, the program ends and every other thread is stopped, finished or not.

## Moving data into a thread

> **Key idea:** a spawned thread may **outlive** the function that started it, so it must **own** what
> it uses.

```rust
// src/main.rs
use std::thread;

fn main() {
    let orders = vec!["latte", "tea", "mocha"];
    let handle = thread::spawn(|| {
        println!("Kitchen got {} orders", orders.len());
    });
    handle.join().unwrap();
}
```

```text
error[E0373]: closure may outlive the current function, but it borrows `orders`, which is owned by the current function
 --> src\main.rs:5:32
  |
5 |     let handle = thread::spawn(|| {
  |                                ^^ may outlive borrowed value `orders`
6 |         println!("Kitchen got {} orders", orders.len());
  |                                           ------ `orders` is borrowed here
```

Rust can't know that the thread finishes before `main` drops `orders`. The compiler's help suggests
`move` (lesson 10.1), which moves `orders` into the closure. A thread can also hand a result back
through `join`:

```rust
// src/main.rs
use std::thread;

fn main() {
    let orders = vec!["latte", "tea", "mocha"];
    let handle = thread::spawn(move || {
        println!("Kitchen got {} orders", orders.len());
        orders.len() * 3
    });
    let minutes = handle.join().unwrap();
    println!("Ready in about {minutes} minutes");
}
```

```text
Kitchen got 3 orders
Ready in about 9 minutes
```

The closure's last expression becomes the value that `join` returns. After the `move`, `main` can't use
`orders` any more: it belongs to the thread now.

## Scoped threads

> **Key idea:** **`thread::scope`** guarantees its threads end before the scope does, so they may
> **borrow** local data.

```rust
// src/main.rs
use std::thread;

fn main() {
    let orders = vec!["latte", "tea", "latte", "mocha"];
    let (lattes, others) = thread::scope(|s| {
        let a = s.spawn(|| orders.iter().filter(|o| **o == "latte").count());
        let b = s.spawn(|| orders.iter().filter(|o| **o != "latte").count());
        (a.join().unwrap(), b.join().unwrap())
    });
    println!("{lattes} lattes, {others} others, {} orders", orders.len());
}
```

```text
2 lattes, 2 others, 4 orders
```

Both threads read `orders` without `move` and without copying it. `thread::scope` (stable since Rust
1.63) waits for every thread spawned inside it before it returns, so the borrows can't outlive
`orders`. Here both threads only read, so sharing the vector is fine; changing shared data needs the
tools in lesson 15.3.

## Common mistakes

- **Forgetting `join`.** When `main` ends, unfinished threads are stopped.
- **Expecting a fixed order of output.** Threads run in an order the operating system chooses.
- **Borrowing local data in `thread::spawn`.** Use `move`, or `thread::scope` when the threads should
  borrow.
- **Using a value after moving it into a thread.** Clone it first if both need it.

## Going further

- *The Rust Programming Language*, [Using Threads to Run Code Simultaneously](https://doc.rust-lang.org/book/ch16-01-threads.html)
- *Standard library*, [`std::thread`](https://doc.rust-lang.org/std/thread/index.html) and
  [`thread::scope`](https://doc.rust-lang.org/std/thread/fn.scope.html)

## Recap

- `thread::spawn(closure)` starts a thread; `handle.join()` waits for it and returns its result.
- The order in which threads run differs from run to run.
- A spawned thread must own its data: use `move`.
- `thread::scope` lets threads borrow local data, because they all end before the scope does.

**You now know how to run code at the same time.** Next, lesson 15.2 lets threads talk to each other
with channels.
