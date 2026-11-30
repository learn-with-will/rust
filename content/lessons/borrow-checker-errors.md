---
slug: borrow-checker-errors
title: "Borrow checker errors"
topic: ownership
kind: troubleshoot
summary: "Read and fix the five ownership errors you will meet most: moved values, a missing mut, reading while changing, two writers, references to locals."
goal: "Read a Rust error message part by part, recognise errors E0382, E0596, E0502, E0499 and E0515, and apply the usual fix for each."
requires: [ownership, references-and-borrowing, slices]
api: ["rustc --explain"]
tags: [errors, borrow-checker, debugging, ownership]
related: [lifetime-errors, ownership, references-and-borrowing]
---
## What you see

> **Key idea:** a borrow checker error **names** the value, **shows** where the trouble started and
> **points** at the line that broke a rule.

The café's till code is growing, and so are the red messages from `cargo run`. They look
alarming, but each one follows the same layout. Here is the first one you'll meet in this lesson:

```rust
// src/main.rs
fn print_ticket(order: String) {
    println!("Ticket: {order}");
}

fn main() {
    let order = String::from("latte");
    for copy in 1..=2 {
        println!("Copy {copy}:");
        print_ticket(order);
    }
}
```

```text
error[E0382]: use of moved value: `order`
 --> src\main.rs:9:22
  |
6 |     let order = String::from("latte");
  |         ----- move occurs because `order` has type `String`, which does not implement the `Copy` trait
7 |     for copy in 1..=2 {
  |     ----------------- inside of this loop
8 |         println!("Copy {copy}:");
9 |         print_ticket(order);
  |                      ^^^^^ value moved here, in previous iteration of loop
```

Read it in this order:

1. **The first line:** `error`, a code in brackets (`E0382`) and what went wrong in words.
2. **The arrow line:** the file, line and column where it noticed the problem.
3. **`^^^^` marks** the main spot; **`----` marks** are the related places that explain it.
4. **`note:` and `help:` lines** that follow (left out here) give background and often the fix.
5. **The code:** `rustc --explain E0382` prints a longer explanation with examples.

The other four errors in this lesson:

```rust
// src/main.rs
fn add_oat_milk(order: &mut String) {
    order.push_str(" with oat milk");
}

fn main() {
    let order = String::from("latte");
    add_oat_milk(&mut order);
    println!("{order}");
}
```

```text
error[E0596]: cannot borrow `order` as mutable, as it is not declared as mutable
 --> src\main.rs:7:18
  |
7 |     add_oat_milk(&mut order);
  |                  ^^^^^^^^^^ cannot borrow as mutable
```

```rust
// src/main.rs
fn main() {
    let mut order = String::from("latte, ");
    order.push_str(&order);
    println!("{order}");
}
```

```text
error[E0502]: cannot borrow `order` as mutable because it is also borrowed as immutable
 --> src\main.rs:3:5
  |
3 |     order.push_str(&order);
  |     ^^^^^^--------^------^
  |     |     |        |
  |     |     |        immutable borrow occurs here
  |     |     immutable borrow later used by call
  |     mutable borrow occurs here
```

```rust
// src/main.rs
fn label(name: &str) -> &str {
    let mut text = String::from("[");
    text.push_str(name);
    text.push(']');
    &text
}

fn main() {
    println!("{}", label("Tea"));
}
```

```text
error[E0515]: cannot return reference to local variable `text`
 --> src\main.rs:5:5
  |
5 |     &text
  |     ^^^^^ returns a reference to data owned by the current function
```

And error E0499, `cannot borrow order as mutable more than once at a time`, from lesson 3.3.

## Why it happens

> **Key idea:** each error is one of the **ownership or borrowing rules**, caught before the program
> runs.

### E0382: use of moved value

`print_ticket(order)` moves the `String` into the function (lesson 3.2). The first round of the
loop does that; in the second round `order` is gone. The message says "in previous iteration of
loop" because the move happened on the same line, one round earlier.

### E0596: cannot borrow as mutable

Only a variable declared with `let mut` may be lent with `&mut` (lesson 3.3). `order` was declared
with plain `let`.

### E0502: borrowed as immutable and mutable at once

`order.push_str(&order)` asks to change `order` while also reading it: the `&order` argument is a
shared borrow, and `push_str` needs a mutable borrow of the same `String`, both during the same
call. If it were allowed, `push_str` could move the text to a bigger heap block while still copying
from the old one.

### E0499: two mutable borrows

Two `&mut` references to one value in use at the same time would let two parts of the code change
it behind each other's back.

### E0515: reference to a local variable

`text` is owned by `label` and dropped when the function ends. A returned `&text` would point to
freed memory, so Rust refuses (lesson 3.3 showed the same problem as E0106 when there was no
parameter).

## How to fix it

> **Key idea:** ask what the code really needs: to **read**, to **change**, or to **own**.

### Moved in a loop: borrow instead

The function only reads the order, so it should borrow it, as the compiler's own note suggests:

```rust
// src/main.rs
fn print_ticket(order: &str) {
    println!("Ticket: {order}");
}

fn main() {
    let order = String::from("latte");
    for copy in 1..=2 {
        println!("Copy {copy}:");
        print_ticket(&order);
    }
}
```

This prints both copies. The compiler also offers `order.clone()`. That works too, but copies the
text on every round for no reason.

### Not declared as mutable: add mut

Do what the help line says: `let mut order = String::from("latte");`. Then think for a second:
should this value really change? Here, yes.

### Reading and changing at once: make a copy first

When you really need to read a value while changing it, take an owned copy before the change:

```rust
// src/main.rs
fn main() {
    let mut order = String::from("latte, ");
    let copy = order.clone();
    order.push_str(&copy);
    println!("{order}");
}
```

This prints `latte, latte, `. The mutable borrow by `push_str` now overlaps only with a borrow of
`copy`, a different `String`.

### Two writers: one after the other

Let each mutable borrow end before the next starts. A borrow ends at its last use:

```rust
// src/main.rs
fn main() {
    let mut order = String::from("latte");
    let till1 = &mut order;
    till1.push_str(" with oat milk");
    let till2 = &mut order;
    till2.push_str(", extra hot");
    println!("{order}");
}
```

This prints `latte with oat milk, extra hot`: `till1` is done before `till2` exists.

### Reference to a local: return the owned value

Return the `String` itself, which moves ownership to the caller:

```rust
// src/main.rs
fn label(name: &str) -> String {
    let mut text = String::from("[");
    text.push_str(name);
    text.push(']');
    text
}

fn main() {
    println!("{}", label("Tea"));
}
```

This prints `[Tea]`. `push(']')` adds a single `char`, as lesson 2.2 described them.

| Error | Usual fix |
|---|---|
| E0382 use of moved value | borrow with `&`, or `clone` on purpose |
| E0596 not declared as mutable | `let mut` |
| E0502 shared and mutable at once | finish reading first, or copy |
| E0499 two mutable borrows | one after the other |
| E0515 reference to a local | return the owned value |

## Recap

- Read an error from the top: code and message, location, `^^^` for the main spot, `---` for the
  related ones, then `note:` and `help:`.
- `rustc --explain E0382` explains any error code with examples.
- Most fixes come from one question: does this code need to read, change or own the value?
- Prefer borrowing over `clone`; prefer returning owned values over references to locals.

**You now know how to read and fix the borrow checker's most common errors.** Next, chapter 4
builds the café's own types, starting with structs in lesson 4.1.
