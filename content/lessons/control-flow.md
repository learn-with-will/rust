---
slug: control-flow
title: "Control flow"
topic: basics
kind: concept
summary: "Make decisions with if, which is an expression in Rust, and repeat work with loop, while and for, including loops that return a value and loop labels."
goal: "Use if/else and if as an expression, repeat with loop, while and for, return a value with break, and stop nested loops with a label."
requires: [functions, tuples-and-arrays]
api: ["if", "loop", "for"]
tags: [if, loops, while, for, ranges, labels]
related: [match, iterators, price-calculator]
---
## Why you need it

> **Key idea:** programs **decide** and **repeat**; Rust has one way to decide and three ways to
> repeat.

The till makes decisions all the time: is this customer a member, so the latte is cheaper? Is
the order big enough to call a second barista? And it repeats work: add up every price on the
order, print each line of the receipt, keep baking batches until there are enough croissants.

Rust's tools for this are `if` for decisions, and `loop`, `while` and `for` for repetition. Most
of it looks like other languages, with two twists: `if` produces a value, and so can `loop`.

## if and else

> **Key idea:** `if` runs a block only when its condition is **true**, and the condition must be a
> `bool`.

```rust
// src/main.rs
fn main() {
    let cups = 4;
    if cups >= 10 {
        println!("Big order: call a second barista");
    } else if cups >= 3 {
        println!("Medium order");
    } else {
        println!("Small order");
    }
}
```

```text
Medium order
```

Rust checks the conditions from the top and runs the **first** block whose condition is true;
`else` catches everything else. No brackets are needed around the condition, but the curly
brackets around each block are required.

The condition must be a `bool`. Some languages treat a number as "true" when it isn't zero; Rust
doesn't:

```rust
// src/main.rs
fn main() {
    let in_stock = 3;
    if in_stock {
        println!("Available");
    }
}
```

```text
error[E0308]: mismatched types
 --> src\main.rs:3:8
  |
3 |     if in_stock {
  |        ^^^^^^^^ expected `bool`, found integer
```

Write what you mean: `if in_stock > 0`.

## if as an expression

> **Key idea:** `if` **produces a value**, so it can sit on the right of `let`.

Since a block is an expression (lesson 2.4), so is an `if`:

```rust
// src/main.rs
fn main() {
    let is_member = true;
    let price = if is_member { 300 } else { 350 };
    println!("Latte: {price} cents");
}
```

```text
Latte: 300 cents
```

Both branches must produce the **same type**, because `price` can only have one type:

```rust
// src/main.rs
fn main() {
    let is_member = false;
    let price = if is_member { 300 } else { "full price" };
    println!("{price}");
}
```

```text
error[E0308]: `if` and `else` have incompatible types
 --> src\main.rs:3:45
  |
3 |     let price = if is_member { 300 } else { "full price" };
  |                                ---          ^^^^^^^^^^^^ expected integer, found `&str`
  |                                |
  |                                expected because of this
```

## loop

> **Key idea:** `loop` repeats **forever**, until a `break`, which can hand back a value.

The café bakes croissants in batches of 12 until it has at least 40:

```rust
// src/main.rs
fn main() {
    let mut stock = 0;
    let batches = loop {
        stock += 12;
        if stock >= 40 {
            break stock / 12;
        }
    };
    println!("Baked {batches} batches, {stock} croissants");
}
```

```text
Baked 4 batches, 48 croissants
```

`stock += 12` is short for `stock = stock + 12`. `break stock / 12;` stops the loop, and the value
after `break` becomes the value of the whole `loop` expression, which goes into `batches`.
`continue` skips the rest of the current round and starts the next one.

## while

> **Key idea:** `while` repeats **as long as** its condition is true.

```rust
// src/main.rs
fn main() {
    let mut croissants = 3;
    while croissants > 0 {
        println!("{croissants} croissants left");
        croissants -= 1;
    }
    println!("Sold out!");
}
```

```text
3 croissants left
2 croissants left
1 croissants left
Sold out!
```

The condition is checked **before** each round; once it is false, the loop ends and the program
continues after it.

## for

> **Key idea:** `for` goes through **each** value of a collection or a range, one at a time.

```rust
// src/main.rs
fn main() {
    let prices = [350, 280, 220];
    let mut total = 0;
    for price in prices {
        total += price;
    }
    println!("Total: {total} cents");

    for number in 1..=3 {
        println!("Calling order {number}");
    }
}
```

```text
Total: 850 cents
Calling order 1
Calling order 2
Calling order 3
```

`for price in prices` gives you each value of the array in turn, with no index to get wrong. A
**range** produces numbers in order: `1..=3` is 1, 2 and 3 (the `=` includes the last number);
`1..3` is only 1 and 2. Most Rust code repeats with `for`: it can't run past the end of an array,
and you can't forget to change a counter.

## Loop labels

> **Key idea:** a **label** lets `break` stop an outer loop from inside an inner one.

```rust
// src/main.rs
fn main() {
    'tables: for table in 1..=3 {
        for seat in 1..=2 {
            if table == 2 && seat == 2 {
                println!("Table 2, seat 2 is reserved: stop seating");
                break 'tables;
            }
            println!("Seat guest at table {table}, seat {seat}");
        }
    }
}
```

```text
Seat guest at table 1, seat 1
Seat guest at table 1, seat 2
Seat guest at table 2, seat 1
Table 2, seat 2 is reserved: stop seating
```

A plain `break` only leaves the innermost loop. A label starts with a single quote (`'tables`), and
`break 'tables` leaves the loop with that label. `&&` means "and": both conditions must be true.

## Common mistakes

- **Using a number as a condition.** `if count` doesn't compile; compare: `if count > 0`.
- **Branches with different types.** In `let x = if ...`, every branch must give the same type.
- **A `loop` without `break`.** It runs forever; press Ctrl+C to stop the program.
- **Off by one with ranges.** `1..3` stops before 3; write `1..=3` to include it.

## Going further

- *The Rust Programming Language*, [Control Flow](https://doc.rust-lang.org/book/ch03-05-control-flow.html)
- *Rust by Example*, [Flow of Control](https://doc.rust-lang.org/rust-by-example/flow_control.html)

## Recap

- `if` / `else if` / `else` runs the first block whose condition is true; conditions must be
  `bool`.
- `if` is an expression: `let price = if member { 300 } else { 350 };`, with matching types.
- `loop` repeats until `break`, which can return a value; `continue` skips to the next round.
- `while` repeats while a condition holds; `for` goes through arrays and ranges like `1..=3`.
- A label such as `'tables` lets `break` leave an outer loop.

**You now know how to make the till decide and repeat.** Next, lesson 2.6 puts the whole chapter
together in the price calculator.
