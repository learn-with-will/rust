---
slug: structs
title: "Structs"
topic: structs-and-enums
kind: concept
summary: "Define the café's own MenuItem type with named fields, create and change values, use shorthand and update syntax, and print a struct with Debug."
goal: "Define a struct, create and update instances, use field init shorthand and struct update syntax, and print with derive(Debug), {:?} and dbg!."
requires: [ownership, functions]
api: ["struct", "#[derive(Debug)]", "dbg!"]
tags: [structs, fields, debug, tuple-structs]
related: [methods, enums, standard-traits]
---
## Why you need it

> **Key idea:** a struct gives a group of values **one name**, and each value a name of its own.

In lesson 2.6 the menu was two arrays, names and prices, kept in step by position. It works for
four items, but nothing connects "Latte" to 350 except their index. Add a third array for "available
today" and one wrong index puts the wrong price next to the wrong drink. A tuple (lesson 2.3) keeps
them together, but `latte.1` doesn't say what the `1` is.

What the till needs is a type of its own: a **menu item**, with a name, a price and whether it is
available.

> **Struct:** a type you define that groups related values, called **fields**, each with a name and
> a type.

## Defining and creating a struct

> **Key idea:** the struct definition is the **template**; each value made from it is an
> **instance**.

```rust
// src/main.rs
struct MenuItem {
    name: String,
    price_cents: u32,
    available: bool,
}

fn main() {
    let latte = MenuItem {
        name: String::from("Latte"),
        price_cents: 350,
        available: true,
    };
    println!("{}: {} cents", latte.name, latte.price_cents);
    if latte.available {
        println!("Available today");
    }
}
```

```text
Latte: 350 cents
Available today
```

- The definition lists each field as `name: type`. Struct names are written in `CamelCase`.
- An instance gives every field a value, in any order, with `field: value`.
- `latte.name` reads one field with a dot.

The struct owns its fields: `latte` owns its `String`, so when `latte` goes out of scope, the name
is dropped with it (lesson 3.2). That's why `name` is a `String` and not a `&str`: the menu item
should own its name, not borrow it from somewhere else.

## Changing fields

> **Key idea:** to change any field, the **whole** instance must be `mut`.

```rust
// src/main.rs
struct MenuItem {
    name: String,
    price_cents: u32,
    available: bool,
}

fn new_item(name: &str, price_cents: u32) -> MenuItem {
    MenuItem {
        name: String::from(name),
        price_cents,
        available: true,
    }
}

fn main() {
    let mut tea = new_item("Tea", 220);
    tea.price_cents = 240;
    tea.available = false;
    println!("{}: {} cents, available: {}", tea.name, tea.price_cents, tea.available);
}
```

```text
Tea: 240 cents, available: false
```

Rust has no way to mark only some fields as mutable; `let mut tea` makes all of them changeable.

`new_item` shows the **field init shorthand**: when a variable has the same name as a field,
`price_cents` is enough instead of `price_cents: price_cents`.

## Struct update syntax

> **Key idea:** `..other` fills in **every field you didn't list** from another instance.

```rust
// src/main.rs
struct MenuItem {
    name: String,
    price_cents: u32,
    available: bool,
}

fn main() {
    let latte = MenuItem {
        name: String::from("Latte"),
        price_cents: 350,
        available: true,
    };
    let iced = MenuItem {
        name: String::from("Iced latte"),
        ..latte
    };
    println!("{} {} {}", iced.name, iced.price_cents, iced.available);
    println!("{} is still here", latte.name);
}
```

```text
Iced latte 350 true
Latte is still here
```

`..latte` copies `price_cents` and `available` from `latte`. Watch out: it works like an assignment,
so it **moves** fields. Here only `u32` and `bool` are taken, which are `Copy`, so `latte` stays
whole. If the `..latte` had also supplied the `name`, the `String` would move to `iced`, and using
`latte.name` afterwards would be the "borrow of moved value" error from lesson 3.2.

## Tuple structs and unit structs

> **Key idea:** a **tuple struct** gives a plain value a meaningful type.

```rust
// src/main.rs
struct Cents(u32);
struct Grams(u32);

fn main() {
    let price = Cents(350);
    let weight = Grams(250);
    println!("{} cents, {} grams", price.0, weight.0);
}
```

```text
350 cents, 250 grams
```

A tuple struct has a name but no field names; you read it with `.0`, `.1`, like a tuple. `Cents`
and `Grams` both hold a `u32`, but they are different types: a function that takes `Cents` won't
accept `Grams` by mistake. A **unit struct** has no fields at all (`struct Closed;`); it's useful
later, with traits (chapter 8).

## Printing a struct

> **Key idea:** `#[derive(Debug)]` lets you **print** a struct for checking with `{:?}`.

`println!("{latte}")` doesn't compile: Rust has no idea how a `MenuItem` should look to a
customer, so it refuses to guess. For a programmer's view, ask Rust to write the printing code for
you:

```rust
// src/main.rs
#[derive(Debug)]
struct MenuItem {
    name: String,
    price_cents: u32,
}

fn main() {
    let latte = MenuItem {
        name: String::from("Latte"),
        price_cents: 350,
    };
    println!("{latte:?}");
    println!("{latte:#?}");
    let with_milk = dbg!(latte.price_cents + 50);
    println!("{with_milk}");
}
```

```text
warning: field `name` is never read
 --> src\main.rs:3:5
  |
2 | struct MenuItem {
  |        -------- field in this struct
3 |     name: String,
  |     ^^^^
  |
  = note: `MenuItem` has a derived impl for the trait `Debug`, but this is intentionally ignored during dead code analysis
  = note: `#[warn(dead_code)]` (part of `#[warn(unused)]`) on by default

MenuItem { name: "Latte", price_cents: 350 }
MenuItem {
    name: "Latte",
    price_cents: 350,
}
[src\main.rs:14:21] latte.price_cents + 50 = 400
400
```

- `#[derive(Debug)]` above the struct is an **attribute**: it asks the compiler to generate the
  code for `Debug` printing. (`Debug` is a *trait*, chapter 8.)
- `{:?}` prints on one line; `{:#?}` prints one field per line.
- `dbg!(expression)` prints the file, the line, the expression and its value, then gives the value
  back, so you can wrap it around an expression in the middle of your code. It writes to the
  error output (lesson 13.1), not the normal output.

The program runs, but first the compiler prints a **warning**. A warning isn't an error: it points
at code that is probably a mistake. Here, no line of your code reads `latte.name`, and printing with
`{:?}` doesn't count. In a real program you would use the field or remove it. While you're still
building a type, `#[allow(dead_code)]` above it switches this particular warning off.

## Common mistakes

- **Leaving out a field.** Creating an instance without every field doesn't compile (unless you use
  `..other`).
- **Changing a field of a non-`mut` instance.** Declare the instance with `let mut`.
- **Using `&str` for owned fields.** A struct that stores text should usually own it as `String`;
  references in structs need lifetimes (lesson 9.2).
- **`..other` moving a `String`.** After the update syntax takes a `String` field, the old instance
  can't be used as a whole.
- **Printing with `{}`.** Use `{:?}` with `#[derive(Debug)]`; customer-facing `{}` printing comes in
  lesson 8.4.

## Going further

- *The Rust Programming Language*, [Defining and Instantiating Structs](https://doc.rust-lang.org/book/ch05-01-defining-structs.html)
  and [An Example Program Using Structs](https://doc.rust-lang.org/book/ch05-02-example-structs.html)
- *Standard library*, [`dbg!`](https://doc.rust-lang.org/std/macro.dbg.html) and
  [`Debug`](https://doc.rust-lang.org/std/fmt/trait.Debug.html)

## Recap

- A struct groups named fields into a type of your own; instances give every field a value.
- The whole instance is mutable or not; there are no mutable single fields.
- Field init shorthand and `..other` save typing; `..other` moves the fields it takes.
- Tuple structs like `Cents(u32)` give a plain value its own type.
- `#[derive(Debug)]` with `{:?}`, `{:#?}` or `dbg!` prints a struct for checking.

**You now know how to define the café's own types.** Next, lesson 4.2 gives `MenuItem` behaviour of
its own with methods.
