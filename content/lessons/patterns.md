---
slug: patterns
title: "Patterns"
topic: trait-objects-and-patterns
kind: concept
summary: "Every place Rust uses patterns, refutable vs. irrefutable patterns, and the full pattern syntax: literals, ranges, |, destructuring, guards, @ bindings and .."
goal: "Use patterns in let, parameters, match, if let, while let and for; tell refutable from irrefutable; and write ranges, alternatives, guards, @ bindings and .. ."
requires: [match, if-let-and-let-else, tuples-and-arrays]
api: ["x @ 1..=3", "Some(n) if n > 10", "Struct { field .. }"]
tags: [patterns, match, destructuring, guards]
related: [match, if-let-and-let-else, enums]
---
## Why you need it

> **Key idea:** a **pattern** describes the **shape** of a value, and Rust uses patterns in far more
> places than `match`.

Since chapter 4 you've written patterns without the full picture: `Some(price)`, `(name, price)`,
`Size::Large`, `_`. The till's code is full of them. This lesson collects where patterns appear and every
piece of pattern syntax, so you can read and write them confidently.

## Where patterns appear

> **Key idea:** `let`, function **parameters**, `match`, `if let`, `while let` and `for` all take
> patterns.

```rust
// src/main.rs
fn print_line(&(name, cups): &(&str, u32)) {
    println!("{cups} x {name}");
}

fn main() {
    let (drink, cups) = ("latte", 2);
    print_line(&(drink, cups));

    let mut queue = vec!["tea", "mocha"];
    while let Some(next) = queue.pop() {
        println!("Making {next}");
    }

    for (number, drink) in ["espresso", "scone"].iter().enumerate() {
        println!("#{} {drink}", number + 1);
    }
}
```

```text
2 x latte
Making mocha
Making tea
#1 espresso
#2 scone
```

- `let (drink, cups) = ...` destructures a tuple (lesson 2.3).
- A **parameter** is a pattern too: `&(name, cups)` takes apart a reference to a tuple right in the
  signature.
- **`while let`** repeats as long as the pattern fits: `pop()` returns `Some` until the vector is empty.
- **`for`** destructures each item: `enumerate` gives `(index, item)` tuples (lesson 10.3).

## Refutable and irrefutable

> **Key idea:** an **irrefutable** pattern always fits; a **refutable** one might not.

`(drink, cups)` fits every two-element tuple: irrefutable. `Some(price)` doesn't fit `None`:
refutable. `let`, parameters and `for` need irrefutable patterns, because there's no "else" for them:

```rust
// src/main.rs
fn main() {
    let special: Option<&str> = None;
    let Some(name) = special;
    println!("{name}");
}
```

```text
error[E0005]: refutable pattern in local binding
 --> src\main.rs:3:9
  |
3 |     let Some(name) = special;
  |         ^^^^^^^^^^ pattern `None` not covered
```

The help that follows suggests `let ... else` (lesson 4.5), the form that says what happens when the
pattern doesn't fit. `match`, `if let` and `while let` are made for refutable patterns.

## Pattern syntax

> **Key idea:** patterns combine **literals**, **ranges**, **alternatives**, **destructuring**,
> **guards** and **bindings**.

```rust
// src/main.rs
enum Line {
    Drink { name: &'static str, cups: u32 },
    Food(&'static str),
    Note,
}

fn describe(line: &Line) -> String {
    match line {
        Line::Drink { name, cups: 0 } => format!("no {name}?"),
        Line::Drink { name, cups: n @ 1..=3 } => format!("{n} x {name}"),
        Line::Drink { name, cups } if *cups > 10 => format!("big order: {cups} x {name}"),
        Line::Drink { name, .. } => format!("several {name}"),
        Line::Food("croissant" | "scone") => String::from("a pastry"),
        Line::Food(other) => format!("food: {other}"),
        Line::Note => String::from("a note"),
    }
}
```

Try it on one line of each kind:

```rust
// src/main.rs (continued)
fn main() {
    let lines = [
        Line::Drink { name: "latte", cups: 0 },
        Line::Drink { name: "latte", cups: 2 },
        Line::Drink { name: "tea", cups: 12 },
        Line::Drink { name: "mocha", cups: 5 },
        Line::Food("scone"),
        Line::Food("soup"),
        Line::Note,
    ];
    for line in &lines {
        println!("{}", describe(line));
    }
}
```

```text
no latte?
2 x latte
big order: 12 x tea
several mocha
a pastry
food: soup
a note
```

Each arm shows one tool:

| Pattern | Matches |
|---|---|
| `cups: 0` | a field with exactly that value (a **literal**) |
| `n @ 1..=3` | a value in the **range** 1 to 3, bound to `n` |
| `... if *cups > 10` | only if the **guard** condition is also true |
| `Line::Drink { name, .. }` | any drink; `..` ignores the other fields |
| `"croissant" \| "scone"` | either **alternative** |
| `Line::Food(other)` | any food, bound to `other` |

The arms are tried from top to bottom, so the order matters: "12 x tea" reaches the guard arm only
because `1..=3` didn't fit first. The compiler still checks that every case is covered (lesson 4.4);
guards don't count toward that check, which is why the plain `Line::Drink { name, .. }` arm is needed.
Patterns also nest: `Some(Line::Food(name))` matches a food inside an `Option`.

## Common mistakes

- **A refutable pattern in `let`.** Error E0005; use `let ... else`, `if let` or `match`.
- **Arms in the wrong order.** A general arm before a specific one hides it; put specific arms first.
- **Expecting a guard to satisfy exhaustiveness.** Add an arm without a guard for the remaining cases.
- **`..` in the middle of a tuple pattern twice.** `(first, .., last)` works; two `..` are ambiguous.

## Going further

- *The Rust Programming Language*, [All the Places Patterns Can Be Used](https://doc.rust-lang.org/book/ch19-01-all-the-places-for-patterns.html),
  [Refutability](https://doc.rust-lang.org/book/ch19-02-refutability.html) and
  [Pattern Syntax](https://doc.rust-lang.org/book/ch19-03-pattern-syntax.html)
- *The Rust Reference*, [Patterns](https://doc.rust-lang.org/reference/patterns.html)

## Recap

- Patterns appear in `let`, parameters, `match`, `if let`, `while let` and `for`.
- `let`, parameters and `for` need irrefutable patterns; refutable ones need `match`, `if let` or
  `let ... else`.
- Literals, ranges (`1..=3`), alternatives (`|`), destructuring, `..` and `_` describe shapes.
- Guards (`if ...`) add conditions; `name @ pattern` binds a value that also matched a pattern.

**You now know the full power of Rust's patterns.** Next, lesson 17.3 models an order's life with the
state pattern.
