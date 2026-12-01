---
slug: advanced-traits
title: "Advanced traits"
topic: advanced-features
kind: concept
summary: "Traits beyond the basics: associated types, operator overloading with Add, supertraits, the newtype pattern around the orphan rule, and fully qualified syntax."
goal: "Use associated types, overload + for your type, require one trait from another, wrap a foreign type in a newtype, and call an ambiguous method by its trait."
requires: [traits, standard-traits, iterators]
api: ["type Item", "impl Add for Cents", "<T as Trait>::method"]
tags: [traits, associated-types, operators, newtype, supertraits]
related: [traits, standard-traits, advanced-types-and-functions]
---
## Why you need it

> **Key idea:** a few more trait tools make your types feel **built in**.

The till adds prices with `+` on plain `u32`s. A `Cents` type (lesson 4.1) would stop prices being
mixed up with grams or table numbers, but then `+` stops working. A receipt printer wants every line to
also be displayable. And a `Vec<String>` of order notes should print nicely, but the orphan rule (lesson
8.2) forbids implementing `Display` for it. This lesson has a tool for each.

## Associated types

> **Key idea:** an **associated type** is a type **chosen by each implementation** of a trait.

You met one in lesson 10.2: `Iterator` has `type Item`, and `next` returns `Option<Self::Item>`. Each
iterator decides its `Item` once, in its `impl`. Why not `trait Iterator<T>` instead? Because then a type
could implement `Iterator<u32>` **and** `Iterator<String>`, and every call would need to say which. With
an associated type there's exactly one implementation per type, and the compiler always knows the item
type.

```rust
// src/main.rs
trait Station {
    type Ticket;
    fn next_ticket(&mut self) -> Self::Ticket;
}

struct Coffee {
    number: u32,
}

impl Station for Coffee {
    type Ticket = String;
    fn next_ticket(&mut self) -> String {
        self.number += 1;
        format!("coffee #{}", self.number)
    }
}

fn main() {
    let mut bar = Coffee { number: 0 };
    println!("{} then {}", bar.next_ticket(), bar.next_ticket());
}
```

```text
coffee #1 then coffee #2
```

## Operator overloading

> **Key idea:** implementing **`std::ops::Add`** makes `+` work for your type.

```rust
// src/main.rs
use std::ops::Add;

#[derive(Debug, Clone, Copy, PartialEq)]
struct Cents(u32);

impl Add for Cents {
    type Output = Cents;

    fn add(self, other: Cents) -> Cents {
        Cents(self.0 + other.0)
    }
}

fn main() {
    let total = Cents(350) + Cents(280);
    println!("{total:?}");
}
```

```text
Cents(630)
```

`a + b` is shorthand for `a.add(b)`. `Add` has an associated type, `Output`: the type of the result.
Each operator has a trait in `std::ops` (`Sub`, `Mul`, `AddAssign` for `+=`, ...). Rust doesn't let you
invent new operators, only give existing ones a meaning for your types.

## Supertraits

> **Key idea:** `trait A: B` means every type implementing `A` must **also** implement `B`.

```rust
// src/main.rs
use std::fmt;

trait ReceiptLine: fmt::Display {
    fn print_line(&self) {
        println!("| {self:<14} |");
    }
}

struct Item(&'static str);

impl fmt::Display for Item {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        f.pad(self.0)
    }
}

impl ReceiptLine for Item {}

fn main() {
    Item("flat white").print_line();
}
```

```text
| flat white     |
```

`ReceiptLine`'s default method uses `{self}`, so it needs `Display`; making `Display` a **supertrait**
guarantees it's there. (`f.pad` writes the text and respects width settings such as `:<14`.)

## The newtype pattern

> **Key idea:** wrap a foreign type in a **one-field tuple struct**, and it becomes your type.

```rust
// src/main.rs
use std::fmt;

struct Notes(Vec<String>);

impl fmt::Display for Notes {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "[{}]", self.0.join("; "))
    }
}

fn main() {
    let notes = Notes(vec![String::from("oat milk"), String::from("extra hot")]);
    println!("Notes: {notes}");
}
```

```text
Notes: [oat milk; extra hot]
```

`Display` and `Vec` both belong to the standard library, so `impl Display for Vec<String>` is refused by
the orphan rule. `Notes` is yours, so implementing `Display` for it is allowed. A newtype costs nothing at
run time; the wrapper only exists for the compiler. The `Cents` above is a newtype too.

## Fully qualified syntax

> **Key idea:** when two traits give a type methods with the **same name**, say which trait you mean.

```rust
// src/main.rs
trait Kitchen {
    fn label(&self) -> String;
}

trait Receipt {
    fn label(&self) -> String;
}

struct Latte;

impl Kitchen for Latte {
    fn label(&self) -> String {
        String::from("LATTE x1 (oat)")
    }
}
```

```rust
// src/main.rs (continued)
impl Receipt for Latte {
    fn label(&self) -> String {
        String::from("Latte  3.50")
    }
}

fn main() {
    println!("{}", Kitchen::label(&Latte));
    println!("{}", <Latte as Receipt>::label(&Latte));
}
```

```text
LATTE x1 (oat)
Latte  3.50
```

`Latte.label()` would be ambiguous (error E0034). `Kitchen::label(&Latte)` names the trait;
`<Latte as Receipt>::label(&Latte)` names both the type and the trait, which is needed for associated
functions without `self`.

## Common mistakes

- **A generic trait parameter where an associated type fits.** If each type has only one sensible
  choice, use `type Item`.
- **Expecting `+` to work for your type automatically.** Implement `Add` (and derive `Copy` if it's a
  small value).
- **Fighting the orphan rule.** Wrap the foreign type in a newtype.
- **Calling an ambiguous method with a dot.** Use `Trait::method(&value)`.

## Going further

- *The Rust Programming Language*, [Advanced Traits](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html)
- *Standard library*, [`std::ops`](https://doc.rust-lang.org/std/ops/index.html)

## Recap

- Associated types (`type Item`) let each implementation choose one type for the trait.
- `std::ops` traits like `Add` give operators a meaning for your types.
- `trait A: B` makes `B` a supertrait that every `A` implementer must have.
- A newtype (`struct Notes(Vec<String>)`) gets around the orphan rule at no run-time cost.
- `Trait::method(&value)` and `<Type as Trait>::method` pick between methods with the same name.

**You now know the advanced trait tools.** Next, lesson 18.2 covers advanced types and functions,
including the never type.
