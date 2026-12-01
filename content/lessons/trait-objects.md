---
slug: trait-objects
title: "Trait objects"
topic: trait-objects-and-patterns
kind: concept
summary: "Keep different types in one list with dyn Trait: trait objects, dynamic vs. static dispatch, dyn compatibility, and how Rust relates to object-oriented code."
goal: "Store different types behind Box<dyn Trait>, explain dynamic vs. static dispatch, spot a trait that isn't dyn compatible, and choose generics or dyn."
requires: [trait-bounds, box-and-deref, vectors]
api: ["Box<dyn Trait>", "&dyn Trait", "dyn compatibility"]
tags: [traits, trait-objects, dyn, polymorphism, oop]
related: [trait-bounds, state-pattern, generics]
---
## Why you need it

> **Key idea:** a **trait object** lets one collection hold **different types** that share a trait.

An order at the café holds menu items **and** combos, both `Priced` (lesson 8.2). With generics
(lesson 8.3), `Vec<T>` holds one type `T`, so an order can't mix them:

```rust
// src/main.rs
trait Priced {
    fn price_cents(&self) -> u32;
}

struct MenuItem {
    price_cents: u32,
}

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
        self.item_prices.iter().sum::<u32>() - self.discount_cents
    }
}

fn main() {
    let order = vec![
        MenuItem { price_cents: 350 },
        Combo { item_prices: vec![350, 280], discount_cents: 50 },
    ];
}
```

```text
error[E0308]: mismatched types
  --> src\main.rs:29:9
   |
29 |         Combo { item_prices: vec![350, 280], discount_cents: 50 },
   |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `MenuItem`, found `Combo`
```

An enum (lesson 4.3) would work if the list of kinds is fixed and known. A trait object works for
**any** type that implements the trait, including ones added later.

> **Trait object:** a value of type `dyn Trait` behind a pointer, such as `Box<dyn Priced>` or
> `&dyn Priced`: "some type that implements `Priced`", decided while the program runs.

## Box<dyn Trait>

```rust
// src/main.rs
trait Priced {
    fn price_cents(&self) -> u32;
}

struct MenuItem {
    price_cents: u32,
}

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
        self.item_prices.iter().sum::<u32>() - self.discount_cents
    }
}

fn main() {
    let order: Vec<Box<dyn Priced>> = vec![
        Box::new(MenuItem { price_cents: 350 }),
        Box::new(Combo { item_prices: vec![350, 280], discount_cents: 50 }),
    ];
    let total: u32 = order.iter().map(|line| line.price_cents()).sum();
    println!("{} lines, {total} cents", order.len());
}
```

```text
2 lines, 930 cents
```

`dyn Priced` has no fixed size (a `MenuItem` and a `Combo` differ), so it must sit behind a pointer:
`Box` here, `&dyn Priced` for a borrowed one. Code using the list can call only what the trait offers.

## Dynamic and static dispatch

> **Key idea:** with a trait object, Rust picks the method **while running**; with generics, **while
> compiling**.

A generic function (lesson 8.1) is copied for each concrete type, so every call goes straight to the
right method: **static dispatch**. A `Box<dyn Priced>` doesn't know its type at compile time. It
stores, next to the pointer to the value, a pointer to a small table of that type's methods (a
**vtable**); `line.price_cents()` looks the method up there: **dynamic dispatch**. That lookup costs a
little at run time and stops some optimizations, in exchange for mixing types.

| Use | When |
|---|---|
| generics, `impl Trait` | one type per use, best performance |
| `dyn Trait` | different types together, or types chosen at run time |

## Dyn compatibility

> **Key idea:** only **dyn compatible** traits can be trait objects (the Reference's term, formerly
> "object safe").

A trait object hides the concrete type, so methods that need to know it can't work through one. For
example, a method returning `Self`:

```rust
// src/main.rs
trait Duplicate {
    fn duplicate(&self) -> Self;
}

struct Cup;

impl Duplicate for Cup {
    fn duplicate(&self) -> Self {
        Cup
    }
}

fn main() {
    let cups: Vec<Box<dyn Duplicate>> = vec![Box::new(Cup)];
    println!("{}", cups.len());
}
```

```text
error[E0038]: the trait `Duplicate` is not dyn compatible
```

What would `duplicate` return through a `Box<dyn Duplicate>`, a `Cup` or something else? The compiler
can't say, so it refuses. The full rules are in the Reference; the common ones: methods may not return
`Self`, and may not have type parameters of their own.

## Is Rust object-oriented?

The Rust Book's answer depends on the definition. Rust has **objects** in the sense of data with
methods (structs and enums with `impl`), and **encapsulation** (private fields behind public methods,
lesson 7.2). It has no **inheritance**: a struct can't inherit another struct's fields. Shared
behaviour comes from traits with default methods (lesson 8.2), and **polymorphism**, code working with
several types, comes from generics and trait objects.

## Common mistakes

- **`Vec<dyn Trait>` without a pointer.** `dyn Trait` has no known size; use `Box<dyn Trait>`.
- **Reaching for trait objects first.** If the kinds are fixed, an enum is simpler and lets you `match`.
- **Calling methods that aren't in the trait.** A `dyn Priced` only offers `Priced`'s methods.
- **Returning `Self` from a method in a trait meant for `dyn`.** That makes it not dyn compatible.

## Going further

- *The Rust Programming Language*, [Characteristics of Object-Oriented Languages](https://doc.rust-lang.org/book/ch18-01-what-is-oo.html)
  and [Using Trait Objects to Abstract over Shared Behavior](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)
- *The Rust Reference*, [Trait objects](https://doc.rust-lang.org/reference/types/trait-object.html)
  and [Dyn compatibility](https://doc.rust-lang.org/reference/items/traits.html#dyn-compatibility)

## Recap

- `Box<dyn Trait>` and `&dyn Trait` hold any type implementing the trait, decided at run time.
- Trait objects use dynamic dispatch through a vtable; generics use static dispatch.
- Only dyn compatible traits can be trait objects; returning `Self` breaks that.
- Rust has objects and encapsulation but no inheritance; traits and generics give polymorphism.

**You now know how to mix types behind a trait.** Next, lesson 17.2 looks at every kind of pattern
Rust offers.
