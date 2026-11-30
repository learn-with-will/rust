---
slug: if-let-and-let-else
title: "if let and let else"
topic: structs-and-enums
kind: concept
summary: "Shorter forms of match for when only one pattern matters: if let, let ... else for early returns, and let chains in the 2024 edition."
goal: "Replace a two-arm match with if let, use let ... else to leave a function early, and combine patterns and conditions with let chains."
requires: [match]
api: ["if let", "let ... else", "&& (let chains)"]
tags: [if-let, let-else, let-chains, option, patterns]
related: [match, result-and-question-mark, patterns]
---
## Why you need it

> **Key idea:** when only **one** pattern matters, `match` is more code than the idea needs.

The till often asks one question: is this drink on the menu, and if so, at what price? With
`match`, that's always two arms, and one of them does nothing:

```rust
match find_price(name) {
    Some(price) => println!("{name}: {price} cents"),
    None => (),
}
```

`()` is "do nothing" (the unit value from lesson 2.3). Rust has shorter forms for this situation.
They don't add any new power, only less noise.

## if let

> **Key idea:** `if let pattern = value { ... }` runs the block **only if** the pattern fits.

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
    if let Some(price) = find_price("Latte") {
        println!("Latte: {price} cents");
    }

    if let Some(price) = find_price("Hot chocolate") {
        println!("Hot chocolate: {price} cents");
    } else {
        println!("No hot chocolate today");
    }
}
```

```text
Latte: 350 cents
No hot chocolate today
```

Read `if let Some(price) = find_price("Latte")` as: "if the result fits the pattern `Some(price)`,
give the value inside the name `price` and run the block". An `else` runs when it doesn't fit. The
pattern can be anything a `match` arm takes, for example
`if let OrderStatus::Ready { counter } = &status`.

The trade-off: `match` checks that every case is handled; `if let` doesn't. Use `if let` when you
really want to ignore the other cases.

## let else

> **Key idea:** `let pattern = value else { leave };` either **unpacks** the value or **leaves**
> right away.

A receipt line needs the price; if the drink isn't on the menu, there's nothing to print, and the
function should stop:

```rust
// src/main.rs
fn find_price(name: &str) -> Option<u32> {
    match name {
        "Espresso" => Some(250),
        "Latte" => Some(350),
        _ => None,
    }
}

fn print_line(name: &str, cups: u32) {
    let Some(price) = find_price(name) else {
        println!("Skipping {name}: not on the menu");
        return;
    };
    println!("{cups} x {name}: {} cents", price * cups);
}

fn main() {
    print_line("Latte", 2);
    print_line("Hot chocolate", 1);
}
```

```text
2 x Latte: 700 cents
Skipping Hot chocolate: not on the menu
```

If the pattern fits, `price` is a normal variable for **the rest of the function**, not just inside
a block. That keeps the main path of the code flat instead of nested inside `if let` after `if let`.
The `else` block must leave: with `return`, `break`, `continue`, or a panic. Otherwise there would
be no value for `price`, and the compiler refuses:

```rust
// src/main.rs
fn main() {
    let special: Option<&str> = None;
    let Some(name) = special else {
        println!("No special today");
    };
    println!("{name}");
}
```

```text
error[E0308]: `else` clause of `let...else` does not diverge
 --> src\main.rs:3:35
  |
3 |       let Some(name) = special else {
  |  ___________________________________^
4 | |         println!("No special today");
5 | |     };
  | |_____^ expected `!`, found `()`
```

*Diverge* means "never continue past this point". The `!` in the message is Rust's type for code
that never finishes normally; lesson 18.2 covers it.

## Let chains

> **Key idea:** in the 2024 edition, `if let` patterns and conditions can be **chained with `&&`**.

Members get 30 cents off drinks that cost at least 3 euros. That's a pattern (the drink has a price)
and two conditions (the customer is a member, the price is high enough):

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
    let is_member = true;
    for name in ["Latte", "Espresso", "Tea"] {
        if is_member && let Some(price) = find_price(name) && price >= 300 {
            println!("{name}: member price {} cents", price - 30);
        } else {
            println!("{name}: no member discount");
        }
    }
}
```

```text
Latte: member price 320 cents
Espresso: no member discount
Tea: no member discount
```

Every part must succeed, from left to right, for the block to run; `price`, set by the pattern, can
be used in the conditions after it. Let chains became stable in **Rust 1.88** and only work in the
**2024 edition**, which `cargo new` uses (lesson 1.1). Before that, the same logic needed an `if let`
inside an `if`.

## Choosing a form

| Situation | Use |
|---|---|
| several cases, each handled | `match` |
| one case matters, ignore the rest | `if let` (with optional `else`) |
| no value means stop here | `let ... else` |
| a pattern plus conditions | let chains |

## Common mistakes

- **`if let` where every case matters.** You lose the exhaustiveness check; use `match`.
- **A `let ... else` whose `else` doesn't leave.** Add `return`, `break` or `continue`.
- **Forgetting that `if let` variables end with the block.** Use `let ... else` when you need the value
  afterwards.
- **Let chains in an older edition.** They need `edition = "2024"` in `Cargo.toml`.

## Going further

- *The Rust Programming Language*, [Concise Control Flow with if let and let...else](https://doc.rust-lang.org/book/ch06-03-if-let.html)
- *The Rust Reference*, [`let` statements](https://doc.rust-lang.org/reference/statements.html#let-statements)
  and [`if let` expressions](https://doc.rust-lang.org/reference/expressions/if-expr.html)
- [Announcing Rust 1.88.0](https://blog.rust-lang.org/2025/06/26/Rust-1.88.0/) (let chains)

## Recap

- `if let pattern = value { ... } else { ... }` handles one pattern and ignores or defaults the rest.
- `let pattern = value else { return; };` unpacks a value for the rest of the function, or leaves.
- The `else` of `let ... else` must diverge: return, break, continue or panic.
- Let chains (`if a && let Some(x) = y && x > 3`) need Rust 1.88 and the 2024 edition.

**You now have every tool for working with enums.** Next, chapter 5 stores many values at once,
starting with vectors in lesson 5.1.
