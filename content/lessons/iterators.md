---
slug: iterators
title: "Iterators"
topic: closures-and-iterators
kind: concept
summary: "What an iterator is: the Iterator trait and next, iter, iter_mut and into_iter, why iterators are lazy, consumers like sum and collect, and your own iterator."
goal: "Call next by hand, choose between iter, iter_mut and into_iter, explain laziness, finish a chain with sum or collect, and implement Iterator for a struct."
requires: [closures, vectors, traits]
api: ["Iterator", ".next()", ".iter() / .into_iter()"]
tags: [iterators, lazy, traits, collections]
related: [iterator-adapters, closures, vectors]
---
## Why you need it

> **Key idea:** an **iterator** hands out the items of a sequence **one at a time**.

Every `for` loop in this course used one without saying so. `for price in &prices` asks the vector
for an iterator and takes items from it until there are none left. Knowing what's underneath unlocks
a whole toolbox: the bill, the busiest hour and the list of sold-out drinks become one-line chains
(lesson 10.3), instead of loops with counters and temporary vectors.

> **Iterator:** a value that produces a sequence of items, one per call to its `next` method, until it
> returns `None`.

## The Iterator trait

> **Key idea:** an iterator is any type with a **`next`** method returning `Option<Item>`.

The standard library defines the trait like this (shortened):

```rust
pub trait Iterator {
    type Item;

    fn next(&mut self) -> Option<Self::Item>;

    // ...and dozens of default methods, such as map, filter and sum
}
```

`type Item` says what kind of item the iterator produces; it's an **associated type**, a type that
belongs to the implementation (lesson 18.1). `next` returns `Some(item)` while there are items, then
`None`. Call it by hand and you see exactly what a `for` loop does:

```rust
// src/main.rs
fn main() {
    let drinks = vec!["latte", "tea"];
    let mut it = drinks.iter();
    println!("{:?}", it.next());
    println!("{:?}", it.next());
    println!("{:?}", it.next());
}
```

```text
Some("latte")
Some("tea")
None
```

`it` must be `mut`, because `next` changes where the iterator is. A `for` loop calls `next` for you
and stops at the first `None`.

## iter, iter_mut and into_iter

> **Key idea:** **how** you ask for an iterator decides whether the items are **borrowed** or
> **owned**.

```rust
// src/main.rs
fn main() {
    let mut prices = vec![350, 280];
    for price in prices.iter() {
        print!("{price} ");
    }
    println!();
    for price in prices.iter_mut() {
        *price += 10;
    }
    println!("{prices:?}");
    for price in prices.into_iter() {
        print!("{price} ");
    }
    println!();
}
```

```text
350 280 
[360, 290]
360 290 
```

| Method | Items are | Same as |
|---|---|---|
| `iter()` | `&T`, shared references | `for x in &v` |
| `iter_mut()` | `&mut T`, mutable references | `for x in &mut v` |
| `into_iter()` | `T`, owned values | `for x in v` |

After `into_iter()`, the vector has been moved into the loop and `prices` can't be used again: the
ownership rules of lesson 3.2, applied one item at a time.

## Iterators are lazy

> **Key idea:** an iterator does **nothing** until something asks it for items.

Methods like `map` return a new iterator that will transform each item **when asked**. Without a
consumer, nothing happens, and the compiler says so:

```rust
// src/main.rs
fn main() {
    let prices = vec![350, 280];
    prices.iter().map(|price| price + 50);
}
```

```text
warning: unused `Map` that must be used
 --> src\main.rs:3:5
  |
3 |     prices.iter().map(|price| price + 50);
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
  = note: iterators are lazy and do nothing unless consumed
```

Methods that return another iterator are called **adapters** (`map`, `filter`, ...). Methods that
pull the items and produce a result are **consumers**:

```rust
// src/main.rs
fn main() {
    let prices = vec![350, 280, 220];
    let with_milk: Vec<u32> = prices.iter().map(|price| price + 50).collect();
    let total: u32 = prices.iter().sum();
    let cheap = prices.iter().filter(|price| **price < 300).count();
    println!("{with_milk:?} total {total}, {cheap} under 3 euros");
}
```

```text
[400, 330, 270] total 850, 2 under 3 euros
```

- `collect` gathers the items into a collection; `Vec<u32>` on the left tells it which.
- `sum` adds them; it too needs to know the result type, here `u32`.
- `filter` keeps the items for which the closure returns `true`; `count` counts them. The closure gets
  a reference to each item, which is itself a `&u32`, hence `**price`.

Laziness is what makes long chains cheap: each item goes through the whole chain before the next one
starts, and no temporary vectors are built in between.

## An iterator of your own

> **Key idea:** implement `next` and your type gets **every** iterator method for free.

```rust
// src/main.rs
struct TicketNumbers {
    next: u32,
    last: u32,
}

impl Iterator for TicketNumbers {
    type Item = u32;

    fn next(&mut self) -> Option<u32> {
        if self.next > self.last {
            return None;
        }
        self.next += 1;
        Some(self.next - 1)
    }
}

fn main() {
    let tickets = TicketNumbers { next: 101, last: 104 };
    let numbers: Vec<u32> = tickets.collect();
    println!("{numbers:?}");
}
```

```text
[101, 102, 103, 104]
```

Only `next` was written; `collect` (and `map`, `filter`, `sum`, ...) are default methods of the trait
(lesson 8.2). `for t in TicketNumbers { next: 1, last: 3 }` works too.

## Common mistakes

- **Building a chain without a consumer.** Nothing runs; the compiler warns `iterators are lazy`.
- **`collect()` or `sum()` without a type.** Rust can't tell what to build; write it on the variable
  or use the turbofish: `collect::<Vec<u32>>()`.
- **Using a vector after `into_iter()`.** It was moved; use `iter()` to borrow.
- **Forgetting `mut` on a hand-driven iterator.** `next` needs `&mut self`.

## Going further

- *The Rust Programming Language*, [Processing a Series of Items with Iterators](https://doc.rust-lang.org/book/ch13-02-iterators.html)
- *Standard library*, [`Iterator`](https://doc.rust-lang.org/std/iter/trait.Iterator.html) and
  [the `std::iter` module](https://doc.rust-lang.org/std/iter/index.html)

## Recap

- An iterator produces items through `next`, which returns `Some(item)` and finally `None`.
- `iter()` borrows items, `iter_mut()` borrows them mutably, `into_iter()` takes ownership.
- Adapters like `map` and `filter` are lazy; consumers like `collect`, `sum` and `count` run the chain.
- Implementing `next` gives a type every iterator method.

**You now know what iterators are and how they work.** Next, lesson 10.3 uses their adapters to write
the till's calculations in a few lines.
