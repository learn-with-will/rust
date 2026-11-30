---
slug: refcell
title: "RefCell and interior mutability"
topic: smart-pointers
kind: concept
summary: "Change data behind a shared reference with RefCell and Cell: borrow rules checked at run time, Rc<RefCell<T>> for shared data, and a cycle that leaks."
goal: "Use RefCell with borrow and borrow_mut, explain the runtime borrow panic, combine Rc<RefCell<T>>, use Cell for Copy values, and break a cycle with Weak."
requires: [rc-and-weak, drop-trait, references-and-borrowing]
api: ["RefCell::borrow_mut", "Rc<RefCell<T>>", "Cell"]
tags: [refcell, cell, interior-mutability, rc, cycles]
related: [rc-and-weak, mutex-and-arc, state-pattern]
---
## Why you need it

> **Key idea:** **interior mutability** means changing data through a **shared** reference, with the
> borrowing rules checked **while the program runs**.

Both tills from lesson 14.3 must add orders to one shared kitchen queue. With `Rc` they can share it,
but `Rc` only gives read access. The compiler is being careful: it can't prove that two tills won't
change the queue at the same moment. But you know they take turns, one order at a time.

For that case Rust has `RefCell<T>`: it moves the borrowing check from compile time to run time. The
rules stay the same (many readers or one writer); breaking them stops the program instead of the
build.

> **RefCell<T>:** a wrapper that allows changing its value through a shared reference, by tracking the
> current borrows while the program runs.

## borrow and borrow_mut

> **Key idea:** `borrow()` lends the value for **reading**, `borrow_mut()` for **changing**.

```rust
// src/main.rs
use std::cell::RefCell;
use std::rc::Rc;

fn main() {
    let queue = Rc::new(RefCell::new(Vec::new()));
    let till1 = Rc::clone(&queue);
    let till2 = Rc::clone(&queue);

    till1.borrow_mut().push(String::from("latte"));
    till2.borrow_mut().push(String::from("tea"));

    println!("Kitchen sees: {:?}", queue.borrow());
}
```

```text
Kitchen sees: ["latte", "tea"]
```

`Rc<RefCell<Vec<String>>>` combines both tools: `Rc` gives several owners, `RefCell` lets each of them
change the contents. `borrow_mut()` returns a guard that acts like `&mut Vec<String>` and ends the
borrow when it's dropped, here at the end of each statement.

## Broken rules panic

> **Key idea:** two overlapping `borrow_mut`s compile fine, then **panic** when they happen.

```rust
// src/main.rs
use std::cell::RefCell;

fn main() {
    let queue = RefCell::new(vec![String::from("latte")]);
    let first = queue.borrow_mut();
    let second = queue.borrow_mut();
    println!("{} {}", first.len(), second.len());
}
```

```text
thread 'main' (30536) panicked at src\main.rs:6:24:
RefCell already borrowed
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

With plain references this would be compile error E0499 (lesson 3.3). With `RefCell` the same mistake
only shows up when that line runs, which is the price of the flexibility: keep `borrow_mut` guards
short-lived, as in the first example, and use `RefCell` only where the compiler's check is really too
strict.

## Cell for simple values

> **Key idea:** **`Cell<T>`** swaps whole values in and out, with no borrows at all.

```rust
// src/main.rs
use std::cell::Cell;

struct Till {
    number: u8,
    served: Cell<u32>,
}

impl Till {
    fn serve(&self) {
        self.served.set(self.served.get() + 1);
    }
}

fn main() {
    let till = Till { number: 1, served: Cell::new(0) };
    till.serve();
    till.serve();
    println!("Till {} served {} customers", till.number, till.served.get());
}
```

```text
Till 1 served 2 customers
```

`serve` takes `&self`, yet changes a counter. `Cell` never hands out references to its contents:
`get` copies the value out and `set` replaces it, so there's nothing to overlap and nothing to panic.
That limits `get` to `Copy` types like numbers. Neither `Cell` nor `RefCell` can be shared between
threads; lesson 15.3 has `Mutex` for that.

## A cycle that leaks

> **Key idea:** with `Rc<RefCell<...>>` you can build a **cycle**, and its values are **never dropped**.

Two kitchen stations each point to the next station in the order flow, the last back to the first:

```rust
// src/main.rs
use std::cell::RefCell;
use std::rc::Rc;

struct Station {
    name: &'static str,
    next: RefCell<Option<Rc<Station>>>,
}

impl Drop for Station {
    fn drop(&mut self) {
        println!("dropping {}", self.name);
    }
}

fn main() {
    let grill = Rc::new(Station { name: "grill", next: RefCell::new(None) });
    let coffee = Rc::new(Station { name: "coffee", next: RefCell::new(None) });
    *grill.next.borrow_mut() = Some(Rc::clone(&coffee));
    *coffee.next.borrow_mut() = Some(Rc::clone(&grill));
    println!("grill owners: {}", Rc::strong_count(&grill));
    println!("end of main");
}
```

```text
grill owners: 2
end of main
```

No "dropping" lines: at the end of `main`, each station's count falls from 2 to 1, because the other
station still owns it. Neither reaches zero; the memory is never freed. Make the link weak and the
cycle no longer keeps anything alive:

```rust
// src/main.rs
use std::cell::RefCell;
use std::rc::{Rc, Weak};

struct Station {
    name: &'static str,
    next: RefCell<Option<Weak<Station>>>,
}

impl Drop for Station {
    fn drop(&mut self) {
        println!("dropping {}", self.name);
    }
}

fn main() {
    let grill = Rc::new(Station { name: "grill", next: RefCell::new(None) });
    let coffee = Rc::new(Station { name: "coffee", next: RefCell::new(None) });
    *grill.next.borrow_mut() = Some(Rc::downgrade(&coffee));
    *coffee.next.borrow_mut() = Some(Rc::downgrade(&grill));
    println!("grill owners: {}", Rc::strong_count(&grill));
    println!("end of main");
}
```

```text
grill owners: 1
end of main
dropping coffee
dropping grill
```

## Common mistakes

- **Holding a `borrow_mut()` guard in a variable while borrowing again.** It panics; keep guards in
  short statements or a small block.
- **Reaching for `RefCell` to silence the borrow checker.** First try to restructure; `RefCell` turns
  compile errors into panics.
- **`Rc` links in both directions.** That's a cycle; make one direction `Weak`.
- **Using `Cell` or `RefCell` across threads.** They aren't thread-safe; use `Mutex` (lesson 15.3).

## Going further

- *The Rust Programming Language*, [RefCell<T> and the Interior Mutability Pattern](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html)
  and [Reference Cycles Can Leak Memory](https://doc.rust-lang.org/book/ch15-06-reference-cycles.html)
- *Standard library*, [`std::cell`](https://doc.rust-lang.org/std/cell/index.html)

## Recap

- `RefCell<T>` allows changes through a shared reference, checking the borrow rules at run time.
- `borrow()` reads, `borrow_mut()` writes; overlapping writes panic.
- `Rc<RefCell<T>>` gives shared ownership of data that can change, in one thread.
- `Cell<T>` replaces whole `Copy` values with `get` and `set`.
- `Rc` cycles leak (their `drop` never runs); `Weak` links break them.

**You've finished chapter 14: you know every smart pointer of the single-threaded till.** Next, chapter
15 runs code at the same time: threads, in lesson 15.1.
