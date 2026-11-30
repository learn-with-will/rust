---
slug: vectors
title: "Vectors"
topic: collections
kind: concept
summary: "Vec<T>, a list that grows: push, read with [i] or get, loop by reference, why adding while holding a reference is refused, and an enum for mixed lines."
goal: "Create and grow a Vec, read elements safely with get, loop with & and &mut, explain the push-while-borrowed error, and store mixed values via an enum."
requires: [slices, match, structs]
api: ["Vec<T>", "vec!", ".get(i)"]
tags: [vectors, collections, indexing, iteration, borrowing]
related: [strings, hash-maps, iterators]
---
## Why you need it

> **Key idea:** a vector is a list that can **grow and shrink** while the program runs.

An order has as many lines as the customer wants: one espresso, or three lattes, two scones and a
tea. Arrays (lesson 2.3) have a length fixed when compiling, so they can't hold it. The till needs
a list that starts empty and grows with each item.

> **Vector:** `Vec<T>`, the standard library's growable list of values of one type `T`, stored next
> to each other on the heap.

## Creating and growing a vector

> **Key idea:** `Vec::new()` or `vec![...]` makes a vector; **`push`** adds to the end.

```rust
// src/main.rs
fn main() {
    let mut order: Vec<&str> = Vec::new();
    order.push("Latte");
    order.push("Scone");
    let prices = vec![350, 280];
    println!("{order:?} {prices:?}, {} lines", order.len());

    let last = order.pop();
    println!("Removed {last:?}, left: {order:?}");
}
```

```text
["Latte", "Scone"] [350, 280], 2 lines
Removed Some("Scone"), left: ["Latte"]
```

- `Vec<&str>` reads "a vector of string slices". With `Vec::new()` the vector starts empty, so Rust
  needs the type written, or a `push` it can learn the type from.
- `vec![350, 280]` is a macro that creates a vector with these values; Rust infers the type.
- `pop` removes the last value and returns an `Option`: `None` if the vector was empty (lesson 4.3).
- The vector must be `mut` to change it.

Like a `String`, a vector keeps a pointer, a length and a capacity on the stack and its values on
the heap. When it's dropped, its values are dropped too.

## Reading values

> **Key idea:** `v[i]` **panics** on a bad index; `v.get(i)` returns an **`Option`**.

```rust
// src/main.rs
fn main() {
    let order = vec!["Latte", "Scone", "Tea"];
    let second = order[1];
    println!("Second line: {second}");
    match order.get(5) {
        Some(item) => println!("Line 6: {item}"),
        None => println!("There is no line 6"),
    }
}
```

```text
Second line: Scone
There is no line 6
```

Change `order[1]` to `order[5]` and the program stops on line 3:

```text
thread 'main' (33400) panicked at src\main.rs:3:23:
index out of bounds: the len is 3 but the index is 5
```

Use `[i]` when a missing value is a bug that should stop the program. Use `get` when the index
comes from outside (a customer typed "line 6") and a missing value is normal.

## Looping over a vector

> **Key idea:** loop over **`&v`** to read and over **`&mut v`** to change, and the vector stays
> yours.

```rust
// src/main.rs
fn main() {
    let mut prices = vec![350, 280, 220];
    for price in &prices {
        println!("{price} cents");
    }
    for price in &mut prices {
        *price += 20;
    }
    println!("After the price rise: {prices:?}");
}
```

```text
350 cents
280 cents
220 cents
After the price rise: [370, 300, 240]
```

In the second loop, `price` is a `&mut i32`: a mutable reference to one value inside the vector.
The `*` in `*price += 20` means "the value this reference points to" (it's called
**dereferencing**; lesson 14.1 explains more). Without the `&`, `for price in prices` would move the
vector into the loop, and `prices` couldn't be used afterwards.

## Holding a reference while adding

> **Key idea:** you can't `push` while a **reference into the vector** is still in use.

```rust
// src/main.rs
fn main() {
    let mut order = vec![String::from("Latte")];
    let first = &order[0];
    order.push(String::from("Scone"));
    println!("First: {first}");
}
```

```text
error[E0502]: cannot borrow `order` as mutable because it is also borrowed as immutable
 --> src\main.rs:4:5
  |
3 |     let first = &order[0];
  |                  ----- immutable borrow occurs here
4 |     order.push(String::from("Scone"));
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ mutable borrow occurs here
5 |     println!("First: {first}");
  |                       ----- immutable borrow later used here
```

It looks harmless: adding to the end doesn't touch the first line. But a vector keeps its values
next to each other. If there's no room left, `push` moves **all** values to a new, bigger block on
the heap and frees the old one. `first` would then point to freed memory. The borrowing rules from
lesson 3.3 stop that. The fix is the usual one: use `first` before the `push`, or take it after.

## Different kinds of lines

> **Key idea:** a vector holds one type, so for **mixed values** use an **enum**.

An order has drinks with a number of cups, food, and notes for the barista. Wrap them in an enum and
the vector holds one type again:

```rust
// src/main.rs
enum Line {
    Drink { name: String, cups: u32 },
    Food(String),
    Note(String),
}

fn main() {
    let order = vec![
        Line::Drink { name: String::from("Latte"), cups: 2 },
        Line::Food(String::from("Scone")),
        Line::Note(String::from("oat milk, please")),
    ];
    for line in &order {
        match line {
            Line::Drink { name, cups } => println!("{cups} x {name}"),
            Line::Food(name) => println!("1 x {name}"),
            Line::Note(text) => println!("Note: {text}"),
        }
    }
}
```

```text
2 x Latte
1 x Scone
Note: oat milk, please
```

And because it's a `match`, the compiler makes sure every kind of line is handled.

## Common mistakes

- **Indexing with a number from outside.** `v[i]` panics on a bad index; use `get`.
- **`for x in v` when you need `v` afterwards.** Loop over `&v` or `&mut v`.
- **Pushing while a reference is in use.** Finish with the reference first.
- **Forgetting `*` when changing through `&mut`.** Write `*price += 20`.

## Going further

- *The Rust Programming Language*, [Storing Lists of Values with Vectors](https://doc.rust-lang.org/book/ch08-01-vectors.html)
- *Standard library*, [`Vec`](https://doc.rust-lang.org/std/vec/struct.Vec.html)

## Recap

- `Vec<T>` is a growable list on the heap; `Vec::new()`, `vec![...]`, `push` and `pop`.
- `v[i]` panics on a bad index; `v.get(i)` returns `Some(&value)` or `None`.
- Loop with `&v` to read and `&mut v` to change, using `*` to reach the value.
- No `push` while a reference into the vector is in use: the values may move.
- An enum lets one vector hold different kinds of values.

**You now know how to keep a list that grows.** Next, lesson 5.2 takes a closer look at text:
strings and UTF-8.
