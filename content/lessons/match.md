---
slug: match
title: "The match expression"
topic: structs-and-enums
kind: concept
summary: "Compare a value against patterns with match: every case must be covered, data inside a variant can be pulled out, and Option is handled safely."
goal: "Write a match over an enum, read the non-exhaustive-patterns error, bind data from variants and Option, and use _ or a name as a catch-all."
requires: [enums]
api: ["match", "_", "Some(x) =>"]
tags: [match, patterns, option, exhaustive]
related: [if-let-and-let-else, patterns, result-and-question-mark]
---
## Why you need it

> **Key idea:** `match` runs **different code for each variant**, and makes sure none is forgotten.

Lesson 4.3 gave the till a `Size` enum and an `OrderStatus` enum, but no way to act on them: a
large drink costs more than a small one, a cancelled order shows its reason. And `Option<u32>`
wouldn't even let you add milk to a price until the `None` case was handled.

All of that is what `match` is for.

> **match:** an expression that compares a value against a list of **patterns**, one per arm, and
> runs the code of the first arm that fits.

## Matching an enum

> **Key idea:** each arm is `pattern => expression`, and the `match` **produces** the value of the
> arm that ran.

```rust
// src/main.rs
enum Size {
    Small,
    Medium,
    Large,
}

fn extra_cents(size: &Size) -> u32 {
    match size {
        Size::Small => 0,
        Size::Medium => 40,
        Size::Large => 80,
    }
}

fn main() {
    for size in [Size::Small, Size::Medium, Size::Large] {
        println!("{} cents extra", extra_cents(&size));
    }
}
```

```text
0 cents extra
40 cents extra
80 cents extra
```

The arms are checked from top to bottom; the first pattern that fits wins. Like `if` (lesson 2.5),
`match` is an expression, so its value is the function's return value here, and every arm must give
the same type. An arm that needs several lines uses a block: `Size::Large => { ... }`.

## Every case covered

> **Key idea:** a `match` must be **exhaustive**: every possible value needs an arm.

Delete the `Size::Large` arm and the program no longer compiles:

```rust
// src/main.rs
enum Size {
    Small,
    Medium,
    Large,
}

fn extra_cents(size: &Size) -> u32 {
    match size {
        Size::Small => 0,
        Size::Medium => 40,
    }
}

fn main() {
    println!("{}", extra_cents(&Size::Large));
}
```

```text
error[E0004]: non-exhaustive patterns: `&Size::Large` not covered
  --> src\main.rs:8:11
   |
 8 |     match size {
   |           ^^^^ pattern `&Size::Large` not covered
```

This is one of Rust's most useful checks. When the café adds `Size::ExtraLarge` next month, the
compiler lists every `match` in the program that doesn't handle it yet. Nothing gets the wrong price
silently.

## Pulling data out of variants

> **Key idea:** a pattern can **name the data** inside a variant, and the arm can use it.

```rust
// src/main.rs
enum OrderStatus {
    Paid(u32),
    Ready { counter: u8 },
    Cancelled { reason: String },
}

fn describe(status: &OrderStatus) -> String {
    match status {
        OrderStatus::Paid(cents) => format!("paid {cents} cents"),
        OrderStatus::Ready { counter } => format!("ready at counter {counter}"),
        OrderStatus::Cancelled { reason } => format!("cancelled: {reason}"),
    }
}

fn main() {
    let orders = [
        OrderStatus::Paid(630),
        OrderStatus::Ready { counter: 2 },
        OrderStatus::Cancelled { reason: String::from("out of oat milk") },
    ];
    for status in &orders {
        println!("{}", describe(status));
    }
}
```

```text
paid 630 cents
ready at counter 2
cancelled: out of oat milk
```

In `OrderStatus::Paid(cents)`, `cents` is a new variable that receives the number stored in the
variant, but only in that arm. `Ready { counter }` does the same for a named field. Because
`describe` takes a `&OrderStatus`, these variables are references to the data, so nothing is moved
out of the order. `for status in &orders` goes through the array by reference for the same reason.

## Matching Option

> **Key idea:** with `match`, you get the value **out of `Some`** and say what happens on `None`.

```rust
// src/main.rs
fn find_price(name: &str) -> Option<u32> {
    match name {
        "Espresso" => Some(250),
        "Latte" => Some(350),
        _ => None,
    }
}

fn main() {
    for name in ["Latte", "Hot chocolate"] {
        match find_price(name) {
            Some(price) => println!("{name}: {price} cents"),
            None => println!("{name} is not on the menu"),
        }
    }
}
```

```text
Latte: 350 cents
Hot chocolate is not on the menu
```

Two `match`es work together here. In `find_price`, patterns can be literal values like `"Latte"`. In
`main`, the `Some(price)` arm only runs when there is a price, and `price` is a plain `u32` you can
calculate with. The `None` arm must be there; leave it out and you get the non-exhaustive error
again. This is how Rust replaces "check for null, if you remember": you can't forget.

## Catch-all arms

> **Key idea:** `_` matches **anything** without naming it; a plain name matches anything and keeps
> it.

```rust
// src/main.rs
fn table_message(table: u8) -> String {
    match table {
        1 => String::from("window table"),
        2 | 3 => String::from("terrace"),
        other => format!("table {other} inside"),
    }
}

fn main() {
    for table in [1, 3, 7] {
        println!("{}", table_message(table));
    }
}
```

```text
window table
terrace
table 7 inside
```

A `u8` has 256 possible values, and nobody writes 256 arms. The last arm, `other`, matches every
value not caught above and stores it in `other`. If you don't need the value, write `_` instead, as
`find_price` did. `2 | 3` means "2 or 3". A catch-all must come **last**: arms below it could never
run, and the compiler warns that they are unreachable.

## Common mistakes

- **Missing a variant.** Error E0004 names it; add an arm, or a catch-all if the rest share one
  behaviour.
- **A catch-all too early.** `_ =>` as the first arm catches everything; put specific arms first.
- **Arms with different types.** Every arm of a `match` used as a value must give the same type.
- **Moving data out of a borrowed enum.** Match on a reference (`&status`, or a `&` parameter) to
  look at the data without taking it.

## Going further

- *The Rust Programming Language*, [The match Control Flow Construct](https://doc.rust-lang.org/book/ch06-02-match.html)
- *Compiler Error Index*, [E0004](https://doc.rust-lang.org/error_codes/E0004.html)

## Recap

- `match value { pattern => expression, ... }` runs the first arm whose pattern fits and produces its
  value.
- A `match` must cover every possible value, so new variants can't be forgotten.
- Patterns like `Paid(cents)` or `Ready { counter }` pull data out of a variant.
- `Some(price) =>` and `None =>` handle an `Option` safely.
- `_` or a plain name catches all remaining values; it goes last.

**You now know how to act on every variant of an enum.** Next, lesson 4.5 shows shorter forms for
when only one case matters: `if let` and `let else`.
