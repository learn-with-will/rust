---
slug: enums
title: "Enums"
topic: structs-and-enums
kind: concept
summary: "Define types that are one of several variants, such as a drink size or an order's status, give variants data, and meet Option, Rust's answer to null."
goal: "Define an enum with plain variants and variants carrying data, choose between an enum and a struct, and explain why Option<T> replaces null."
requires: [structs, methods]
api: ["enum", "Option<T>", "Some / None"]
tags: [enums, variants, option, null]
related: [match, if-let-and-let-else, state-pattern]
---
## Why you need it

> **Key idea:** an enum is a type whose value is **exactly one** of a fixed list of possibilities.

A drink is small, medium or large: never two of those, never "medium-ish". An order is placed,
paid, ready or cancelled. You could store the size as a number (1, 2, 3) or as text ("medium"), but
then nothing stops a bug from storing 7 or "meduim", and every reader has to know what the numbers
mean.

Rust lets you list the possibilities as a type of their own. The compiler then makes sure a value is
always one of them.

> **Enum:** short for *enumeration*, a type defined by listing its possible values, called
> **variants**.

## Defining an enum

> **Key idea:** each variant is written as `Enum::Variant`, and every value is **one** variant.

```rust
// src/main.rs
#[derive(Debug)]
enum Size {
    Small,
    Medium,
    Large,
}

#[derive(Debug)]
struct OrderLine {
    drink: String,
    size: Size,
}

fn main() {
    let line = OrderLine { drink: String::from("Latte"), size: Size::Large };
    println!("{line:?}");
    println!("{} in size {:?}", line.drink, line.size);
    for size in [Size::Small, Size::Medium] {
        println!("Also on offer: {size:?}");
    }
}
```

```text
OrderLine { drink: "Latte", size: Large }
Latte in size Large
Also on offer: Small
Also on offer: Medium
```

`Size` is now a type like any other: a struct field can have it, and a function can take it as a
parameter (`fn extra_cents(size: Size)`). Variants are reached through the enum's name with `::`.
A typo like `Size::Meduim` is a compile error, not a bug found by a customer.

## Variants with data

> **Key idea:** each variant can **carry its own data**, of different kinds.

An order's status needs more than a name. A paid order should remember the amount, a ready order the
counter it waits at, a cancelled one the reason:

```rust
// src/main.rs
#[allow(dead_code)]
#[derive(Debug)]
enum OrderStatus {
    Placed,
    Paid(u32),
    Ready { counter: u8 },
    Cancelled { reason: String },
}

fn main() {
    let statuses = [
        OrderStatus::Placed,
        OrderStatus::Paid(630),
        OrderStatus::Ready { counter: 2 },
        OrderStatus::Cancelled { reason: String::from("out of oat milk") },
    ];
    for status in statuses {
        println!("{status:?}");
    }
}
```

```text
Placed
Paid(630)
Ready { counter: 2 }
Cancelled { reason: "out of oat milk" }
```

The four variants show the three shapes a variant can have:

- **no data**, like `Placed`;
- **unnamed values**, like a tuple struct: `Paid(u32)`;
- **named fields**, like a struct: `Ready { counter: u8 }`.

The data inside the variants isn't read by any code yet (that takes `match`), so
`#[allow(dead_code)]` switches off the "never read" warning from lesson 4.1. All four are the same
type, `OrderStatus`, which is why they fit in one array. With structs you'd
need four types and couldn't put them in one array. An `impl OrderStatus` block can hold methods,
just as for structs; to look inside a variant, you need `match` (lesson 4.4).

| Use | When the value |
|---|---|
| a struct | has **all** of its fields at once |
| an enum | is **one of** several possibilities |

## Option instead of null

> **Key idea:** a value that might be missing has the type **`Option<T>`**: either `Some(value)` or
> `None`.

Many languages have `null`, a special "no value" that any variable might secretly hold. Forget to
check for it, and the program crashes when it uses the missing value. Rust has no `null`. Instead,
the standard library defines this enum:

```rust
enum Option<T> {
    None,
    Some(T),
}
```

`T` stands for "any type" (chapter 8 explains this). `Option` and its variants `Some` and `None` are
so common that you can use them without the `Option::` prefix.

```rust
// src/main.rs
fn main() {
    let todays_special: Option<&str> = Some("Flat white");
    let tomorrows_special: Option<&str> = None;
    println!("{todays_special:?} {tomorrows_special:?}");
}
```

```text
Some("Flat white") None
```

The point: an `Option<u32>` is **not** a `u32`. You can't use it as a number by accident:

```rust
// src/main.rs
fn main() {
    let price: Option<u32> = Some(350);
    let with_milk = price + 50;
    println!("{with_milk}");
}
```

```text
error[E0369]: cannot add `{integer}` to `Option<u32>`
 --> src\main.rs:3:27
  |
3 |     let with_milk = price + 50;
  |                     ----- ^ -- {integer}
  |                     |
  |                     Option<u32>
```

To get at the `u32`, your code must first deal with the `None` case. Where a type is a plain `u32`,
you know the value is always there; where it is `Option<u32>`, the compiler makes sure you handle its
absence. The next two lessons show how.

> **You might think:** `None` is just Rust's word for `null`.
> **Actually:** `None` can only appear where the type **says** `Option`. A plain `String` or `u32` can
> never be missing.

## Common mistakes

- **Using strings or numbers for a fixed set of choices.** `"medium"` can be misspelled; `Size::Medium`
  can't.
- **Forgetting the enum's name.** Write `Size::Large`, not `Large` (except for `Some` and `None`).
- **Treating `Option<T>` like `T`.** Adding to, printing with `{}` or calling methods of `T` needs
  the `None` case handled first.
- **A struct with many "maybe" fields.** If only some fields make sense in each situation, an enum
  with data per variant is usually clearer.

## Going further

- *The Rust Programming Language*, [Defining an Enum](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html)
- *Standard library*, [`Option`](https://doc.rust-lang.org/std/option/enum.Option.html)

## Recap

- An enum lists the variants a value can be; a value is exactly one of them.
- Variants can carry no data, unnamed values, or named fields.
- Structs hold all their fields at once; enums hold one variant at a time.
- `Option<T>` is `Some(value)` or `None`; Rust has no `null`.
- An `Option<T>` can't be used as a `T` until the `None` case is handled.

**You now know how to model "one of several" in the type system.** Next, lesson 4.4 looks inside
enums with `match`.
