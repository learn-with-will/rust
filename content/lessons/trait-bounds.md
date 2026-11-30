---
slug: trait-bounds
title: "Trait bounds"
topic: generics-and-traits
kind: concept
summary: "Write functions that accept any type with a trait: impl Trait parameters, <T: Trait>, several bounds with +, where clauses, and returning impl Trait."
goal: "Accept any type that implements a trait with impl Trait or <T: Trait>, combine bounds with + and where, and return impl Trait."
requires: [traits, generics]
api: ["&impl Trait", "<T: Trait>", "where"]
tags: [traits, generics, bounds, impl-trait]
related: [traits, standard-traits, trait-objects]
---
## Why you need it

> **Key idea:** a **trait bound** says "any type, as long as it has this trait".

Lesson 8.2 gave menu items and combos a `Priced` trait. The receipt printer should accept both, and
whatever priced thing the café invents next. In lesson 8.1 the generic `smallest<T>` couldn't use
`<` until `T` was limited to types that can be compared. Trait bounds are that limit, written for your
own traits.

## The café's priced types

Every example in this lesson starts with these types:

```rust
// src/main.rs
use std::fmt::Debug;

trait Priced {
    fn price_cents(&self) -> u32;
}

#[derive(Debug)]
struct MenuItem {
    name: String,
    price_cents: u32,
}

#[derive(Debug)]
struct Combo {
    item_prices: Vec<u32>,
    discount_cents: u32,
}

impl Priced for MenuItem {
    fn price_cents(&self) -> u32 {
        self.price_cents
    }
}
```

```rust
// src/main.rs (continued)
impl Priced for Combo {
    fn price_cents(&self) -> u32 {
        let mut total = 0;
        for price in &self.item_prices {
            total += price;
        }
        total - self.discount_cents
    }
}
```

## impl Trait as a parameter

> **Key idea:** `item: &impl Priced` accepts a reference to **any** type that implements `Priced`.

```rust
// src/main.rs (continued)
fn print_price(item: &impl Priced) {
    println!("{} cents", item.price_cents());
}

fn total<T: Priced>(items: &[T]) -> u32 {
    let mut sum = 0;
    for item in items {
        sum += item.price_cents();
    }
    sum
}
```

`print_price` will work with a `MenuItem` and a `Combo` alike (the `main` below shows it). Inside,
it may only call what `Priced` promises: `item.name` wouldn't compile, because not every priced type
has a name.

## The longer form: <T: Trait>

> **Key idea:** `fn total<T: Priced>(...)` is a generic function **with a bound** on `T`.

`impl Priced` is short for a type parameter with a bound. `total` uses the long form,
`<T: Priced>`, because the bound applies to the items of a slice: `&[T]` means a slice whose
items all have the **same** type `T`, any type that is `Priced`. The two forms differ when there are
several parameters:

| Signature | Accepts |
|---|---|
| `fn pair(a: &impl Priced, b: &impl Priced)` | two priced values of any types |
| `fn pair<T: Priced>(a: &T, b: &T)` | two priced values of the **same** type |

Like any generic, both forms are compiled into a separate copy for each type used (lesson 8.1), so a
bound costs nothing at run time.

## Several bounds and where

> **Key idea:** `+` asks for **several** traits; `where` moves long bounds out of the way.

```rust
// src/main.rs (continued)
fn print_details<T>(item: &T)
where
    T: Priced + Debug,
{
    println!("{item:?} costs {} cents", item.price_cents());
}
```

`T: Priced + Debug` means `T` must implement both: `Priced` for `price_cents`, and the standard
library's `Debug` for `{:?}`. The `where` clause holds the same bounds as `<T: Priced + Debug>`, but
keeps the function's first line short.

Now use all three functions:

```rust
// src/main.rs (continued)
fn main() {
    let latte = MenuItem { name: String::from("Latte"), price_cents: 350 };
    let breakfast = Combo { item_prices: vec![350, 280], discount_cents: 50 };
    print_price(&latte);
    print_price(&breakfast);
    print_details(&breakfast);

    let scone = MenuItem { name: String::from("Scone"), price_cents: 280 };
    println!("{} and {}:", latte.name, scone.name);
    println!("{} cents", total(&[latte, scone]));
}
```

```text
350 cents
580 cents
Combo { item_prices: [350, 280], discount_cents: 50 } costs 580 cents
Latte and Scone:
630 cents
```

## A type without the trait

> **Key idea:** passing a type that **lacks** the trait is caught when compiling.

```rust
// src/main.rs
trait Priced {
    fn price_cents(&self) -> u32;
}

fn print_price(item: &impl Priced) {
    println!("{} cents", item.price_cents());
}

fn main() {
    print_price(&350);
}
```

```text
error[E0277]: the trait bound `{integer}: Priced` is not satisfied
  --> src\main.rs:10:17
   |
10 |     print_price(&350);
   |     ----------- ^^^^ the trait `Priced` is not implemented for `{integer}`
   |     |
   |     required by a bound introduced by this call
```

A bare number isn't priced. (Because `Priced` is your trait, the orphan rule would allow
`impl Priced for u32`, if that made sense.)

## Returning impl Trait

> **Key idea:** `-> impl Priced` returns **some** priced type without naming it.

```rust
// src/main.rs
trait Priced {
    fn price_cents(&self) -> u32;
}

struct MenuItem {
    price_cents: u32,
}

impl Priced for MenuItem {
    fn price_cents(&self) -> u32 {
        self.price_cents
    }
}

fn todays_special() -> impl Priced {
    MenuItem { price_cents: 340 }
}

fn main() {
    println!("Special: {} cents", todays_special().price_cents());
}
```

```text
Special: 340 cents
```

The caller only knows "something `Priced`". That's handy when the real type is long to write, which
you'll meet with iterators and closures in chapter 10. One limit: the function must always return the
**same** type; returning a `MenuItem` in one branch and a `Combo` in another needs trait objects
(lesson 17.1).

## Implementing a trait for many types at once

The standard library uses bounds in `impl` blocks too. It implements its `ToString` trait for every
type that implements `Display` (lesson 8.4): `impl<T: Display> ToString for T`. That's why anything
you can print with `{}` also has a `.to_string()` method. Such an implementation is called a **blanket
implementation**.

## Common mistakes

- **Using a method the bound doesn't promise.** With `&impl Priced` you can call `price_cents`,
  nothing else; add more bounds with `+`.
- **Expecting `<T: Priced>` to accept two different types.** One `T` is one type; use two `impl Priced`
  parameters or two type parameters.
- **Returning different types from `-> impl Trait`.** All branches must return the same type.
- **Forgetting to import a trait used in a bound.** `Debug` needs `use std::fmt::Debug;` (or the full
  path `std::fmt::Debug`).

## Going further

- *The Rust Programming Language*, [Traits as Parameters](https://doc.rust-lang.org/book/ch10-02-traits.html#traits-as-parameters)
  and [Returning Types That Implement Traits](https://doc.rust-lang.org/book/ch10-02-traits.html#returning-types-that-implement-traits)
- *The Rust Reference*, [Trait and lifetime bounds](https://doc.rust-lang.org/reference/trait-bounds.html)

## Recap

- `&impl Priced` accepts any type that implements `Priced`; `<T: Priced>` is the same with a name.
- One type parameter means one type; two `impl Trait` parameters may be different types.
- `T: A + B` requires several traits; `where` keeps long bounds readable.
- Missing a required trait is error E0277 at compile time.
- `-> impl Trait` returns one concrete type without naming it.

**You now know how to write code for any type with a given behaviour.** Next, lesson 8.4 meets the
standard library's most useful traits.
