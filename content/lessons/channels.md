---
slug: channels
title: "Channels"
topic: concurrency
kind: task
summary: "Threads talk by sending messages: an mpsc channel from the tills to the kitchen, ownership moving with each message, several senders, and when the loop ends."
goal: "Create a channel with mpsc::channel, send values from one or more threads, receive them in a loop, and make the loop end by dropping the senders."
requires: [threads, ownership]
api: ["mpsc::channel", "Sender::send", "for msg in receiver"]
tags: [channels, mpsc, message-passing, threads]
related: [threads, mutex-and-arc, thread-pool]
---
## Why you need it

> **Key idea:** instead of sharing data, threads can **send each other messages**.

The till takes orders; the kitchen makes them. They work at the same time, so they're separate
threads. The till needs a way to hand over each ticket the moment it's taken, and the kitchen a way
to wait for the next one. Sharing a list that both change at once is risky (lesson 15.3 shows how to do
it safely). Often simpler: pass the tickets along, like a ticket rail between counter and kitchen.

> **Channel:** a one-way connection between threads, with a **sender** end that puts values in and a
> **receiver** end that takes them out, in the order they were sent.

Rust's standard channel lives in `std::sync::mpsc`: **m**ultiple **p**roducer, **s**ingle
**c**onsumer. Many senders, one receiver.

## Try it

**Step 1. One till, one kitchen.**

```rust
// src/main.rs
use std::sync::mpsc;
use std::thread;

fn main() {
    let (till, kitchen) = mpsc::channel();
    let handle = thread::spawn(move || {
        for ticket in kitchen {
            println!("Kitchen: making {ticket}");
        }
        println!("Kitchen: no more tickets");
    });
    for drink in ["latte", "tea", "mocha"] {
        till.send(String::from(drink)).unwrap();
    }
    drop(till);
    handle.join().unwrap();
}
```

```text
Kitchen: making latte
Kitchen: making tea
Kitchen: making mocha
Kitchen: no more tickets
```

- `mpsc::channel()` returns a tuple: the sender (`till`) and the receiver (`kitchen`). Rust infers the
  message type, `String`, from what is sent.
- The kitchen thread `move`s the receiver in. `for ticket in kitchen` waits for each message and
  stops when the channel is closed.
- `till.send(...)` returns a `Result`: `Err` if the receiver no longer exists.
- `drop(till)` closes the sending side. Then the kitchen's loop ends and its thread finishes.

**Step 2. Sending gives the value away.** A sent value moves to the receiving thread:

```rust
// src/main.rs
use std::sync::mpsc;

fn main() {
    let (till, kitchen) = mpsc::channel();
    let ticket = String::from("latte");
    till.send(ticket).unwrap();
    println!("Sent {ticket}");
    println!("Got {}", kitchen.recv().unwrap());
}
```

```text
error[E0382]: borrow of moved value: `ticket`
 --> src\main.rs:7:21
  |
5 |     let ticket = String::from("latte");
  |         ------ move occurs because `ticket` has type `String`, which does not implement the `Copy` trait
6 |     till.send(ticket).unwrap();
  |               ------ value moved here
7 |     println!("Sent {ticket}");
  |                     ^^^^^^ value borrowed here after move
```

This is ownership doing concurrency work: once a ticket is sent, the till can't change it while the
kitchen reads it. (`recv()` waits for one message and returns it, or an `Err` once the channel is
closed; `try_recv()` returns at once, with or without a message.)

**Step 3. Two tills.** Clone the sender for each extra producer:

```rust
// src/main.rs
use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();
    for till in 1..=2 {
        let tx = tx.clone();
        thread::spawn(move || {
            for drink in ["latte", "tea"] {
                tx.send(format!("till {till}: {drink}")).unwrap();
            }
        });
    }
    drop(tx);
    for ticket in rx {
        println!("Kitchen: {ticket}");
    }
    println!("All tickets done");
}
```

```text
Kitchen: till 1: latte
Kitchen: till 1: tea
Kitchen: till 2: latte
Kitchen: till 2: tea
All tickets done
```

Each till thread owns its own clone of the sender. The tickets from one till arrive in the order it
sent them, but the two tills' tickets can mix differently on every run. The kitchen loop (here in
`main`) ends once **every** sender is dropped: the clones when their threads finish, and the original
`tx` by the explicit `drop(tx)`.

## When the receiving loop never ends

> **Key idea:** the loop ends only when **all** senders are gone, including the original.

Leave out `drop(tx)` in step 3 and the program hangs after the last ticket: the original sender still
exists in `main`, so the channel never closes, and `for ticket in rx` waits forever for a message that
will never come. Press Ctrl+C to stop it. Whenever a channel's receiving loop doesn't finish, look for a
sender that's still alive.

## Common mistakes

- **Not dropping the original sender.** The receiving loop waits forever.
- **Using a value after sending it.** It moved to the other thread; clone it first if you need both.
- **Expecting messages from several senders in a fixed order.** Only each sender's own order is kept.
- **Trying to clone the receiver.** `mpsc` has one consumer; share work between several consumers with
  a `Mutex` around the receiver (lesson 20.2).

## Going further

- *The Rust Programming Language*, [Using Message Passing to Transfer Data Between Threads](https://doc.rust-lang.org/book/ch16-02-message-passing.html)
- *Standard library*, [`std::sync::mpsc`](https://doc.rust-lang.org/std/sync/mpsc/index.html)

## Recap

- `mpsc::channel()` gives a sender and a receiver; messages arrive in the order each sender sent them.
- `send` moves the value to the receiving thread.
- `for msg in receiver` waits for messages and ends when every sender has been dropped.
- Clone the sender for each extra producer thread.

**You now know how threads pass work to each other.** Next, lesson 15.3 lets threads share and change
the same data safely.
