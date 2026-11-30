---
slug: traits
title: "Traits"
topic: generics-and-traits
kind: concept
summary: "Describe shared behaviour with a trait: a Priced trait for menu items and combos, required and default methods, and the rule about whose traits you may implement."
goal: "Define a trait, implement it for several types, write and override default methods, and explain the orphan rule."
requires: [generics, methods]
api: ["trait", "impl Trait for Type", "default method"]
tags: [traits, interfaces, default-methods, orphan-rule]
related: [trait-bounds, standard-traits, trait-objects]
---
## Why you need it

> **Key idea:** a **trait** names a behaviour that different types can share.

The café now sells combos: a latte and a croissant together, 50 cents cheaper. A combo isn't a menu
item: it holds several items and a discount. But the till treats both the same way at the
register: *what does it cost, and how is that printed?*

A trait lets you say exactly that: "anything that is **priced** has a price in cents and a label".
Then code can work with menu items, combos and anything priced later, without caring which.

> **Trait:** a set of methods that a type can implement. A type that implements a trait promises to
> provide those methods. Other languages call a similar idea an *interface*.

## Defining and implementing a trait

> **Key idea:** `trait Name { ... }` lists the methods; `impl Name for Type { ... }` provides them.

```rust
// src/main.rs
trait Priced {
    fn price_cents(&self) -> u32;

    fn label(&self) -> String {
        let cents = self.price_cents();
        format!("{}.{:02} euros", cents / 100, cents % 100)
    }
}

struct MenuItem {
    name: String,
    price_cents: u32,
}

impl Priced for MenuItem {
    fn price_cents(&self) -> u32 {
        self.price_cents
    }
}
```

The trait has two methods:

- **`price_cents`** ends with `;` instead of a body: it is a **required** method. Every type that
  implements `Priced` must write it.
- **`label`** has a body: it is a **default method**. Types get it for free, and it may call the
  required methods through `self`.

`impl Priced for MenuItem` provides the required method. A `MenuItem` now has both `price_cents()`
and `label()`.

## A second type

> **Key idea:** each type implements the trait **its own way**, and may **override** defaults.

```rust
// src/main.rs (continued)
struct Combo {
    name: String,
    items: Vec<MenuItem>,
    discount_cents: u32,
}

impl Priced for Combo {
    fn price_cents(&self) -> u32 {
        let mut total = 0;
        for item in &self.items {
            total += item.price_cents();
        }
        total - self.discount_cents
    }

    fn label(&self) -> String {
        let cents = self.price_cents();
        format!("{}.{:02} euros (save {} cents)", cents / 100, cents % 100, self.discount_cents)
    }
}
```

`Combo` computes its price from its items. It also writes its own `label`, which **overrides** the
default, to show the saving. Use both:

```rust
// src/main.rs (continued)
fn main() {
    let croissant = MenuItem { name: String::from("Croissant"), price_cents: 280 };
    println!("{}: {}", croissant.name, croissant.label());

    let breakfast = Combo {
        name: String::from("Breakfast"),
        items: vec![
            MenuItem { name: String::from("Latte"), price_cents: 350 },
            MenuItem { name: String::from("Croissant"), price_cents: 280 },
        ],
        discount_cents: 50,
    };
    println!("{}: {}", breakfast.name, breakfast.label());
}
```

```text
Croissant: 2.80 euros
Breakfast: 5.80 euros (save 50 cents)
```

So far this only looks like two `impl` blocks with methods of the same name. The pay-off comes in
lesson 8.3: a function that accepts **anything `Priced`**.

## Required means required

> **Key idea:** leaving out a required method is a **compile error**, not a surprise at run time.

```rust
// src/main.rs
trait Priced {
    fn price_cents(&self) -> u32;
}

struct Tea;

impl Priced for Tea {}

fn main() {}
```

```text
error[E0046]: not all trait items implemented, missing: `price_cents`
 --> src\main.rs:7:1
  |
2 |     fn price_cents(&self) -> u32;
  |     ----------------------------- `price_cents` from trait
...
7 | impl Priced for Tea {}
  | ^^^^^^^^^^^^^^^^^^^ missing `price_cents` in implementation
```

(`struct Tea;` is a unit struct from lesson 4.1: a type with no fields.)

## Whose traits you may implement

> **Key idea:** you can implement a trait for a type only if **the trait or the type is yours**.

```rust
// src/main.rs
use std::fmt;

impl fmt::Display for Vec<u32> {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{} prices", self.len())
    }
}

fn main() {}
```

```text
error[E0117]: only traits defined in the current crate can be implemented for types defined outside of the crate
 --> src\main.rs:3:1
  |
3 | impl fmt::Display for Vec<u32> {
  | ^^^^^^^^^^^^^^^^^^^^^^--------
  |                       |
  |                       `Vec` is not defined in the current crate
  |
  = note: impl doesn't have any local type before any uncovered type parameters
  = note: for more information see https://doc.rust-lang.org/reference/items/implementations.html#orphan-rules
  = note: define and implement a trait or new type instead
```

`Display` (the standard library's trait for `{}` printing, lesson 8.4) and `Vec` both belong to the
standard library. If any crate could implement any trait for any type, two crates might both
implement `Display` for `Vec<u32>`, and Rust wouldn't know which to use. This rule is called the
**orphan rule**. What you *can* do: implement your traits (`Priced`) for anybody's types, and anybody's
traits (`Display`) for your types (`MenuItem`). Lesson 18.1 shows a way around it, the newtype
pattern.

## Common mistakes

- **Writing a body in the trait and expecting it to be required.** A method with a body is a default;
  types may skip it.
- **Calling a trait method from another module without the trait in scope.** Add a `use` for the trait
  (for example `use crate::menu::Priced;`).
- **Implementing an outside trait for an outside type.** The orphan rule forbids it; wrap the type in
  your own (lesson 18.1).
- **Forgetting `&self` in the trait's method.** It's needed to call the method on a value.

## Going further

- *The Rust Programming Language*, [Defining Shared Behavior with Traits](https://doc.rust-lang.org/book/ch10-02-traits.html)
- *The Rust Reference*, [Traits](https://doc.rust-lang.org/reference/items/traits.html) and
  [Implementations: orphan rules](https://doc.rust-lang.org/reference/items/implementations.html#orphan-rules)

## Recap

- A trait lists methods types can share; `impl Trait for Type` provides them.
- Methods without a body are required; methods with a body are defaults that types may override.
- Default methods can call required methods through `self`.
- A missing required method is a compile error (E0046).
- The orphan rule: implement a trait for a type only if the trait or the type is defined in your crate.

**You now know how to describe behaviour shared by several types.** Next, lesson 8.3 writes functions
that accept any type with a given trait: trait bounds.
