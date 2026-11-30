---
slug: standard-traits
title: "Standard library traits"
topic: generics-and-traits
kind: concept
summary: "The traits every Rust type meets: Display for printing, Debug, Clone and Copy, comparing and sorting, Hash, Default, and From/Into, and which ones derive can write."
goal: "Implement Display, derive Debug, Clone, Copy, PartialEq, Ord, Hash and Default, choose Clone or Copy, and convert values with From and Into."
requires: [trait-bounds, structs, hash-maps]
api: ["impl fmt::Display", "#[derive(...)]", "From / Into"]
tags: [traits, display, derive, clone, ordering, conversion]
related: [traits, custom-error-types, advanced-traits]
---
## Why you need it

> **Key idea:** a few **standard traits** decide what your types can do with the rest of Rust.

Can a `MenuItem` be printed on a receipt with `{}`? Can prices be sorted, compared with `==`, used as
hash map keys, copied like numbers? For your own types, the answer to each is "only if the type
implements the matching trait". The standard library defines these traits; `println!`, `sort`,
`HashMap` and friends require them through trait bounds (lesson 8.3).

Most of them can be written for you with `#[derive(...)]`, which you've used for `Debug` since
lesson 4.1.

## Display: printing for people

> **Key idea:** `{}` needs **`Display`**, which you always write yourself.

```rust
// src/main.rs
use std::fmt;

struct MenuItem {
    name: String,
    price_cents: u32,
}

impl fmt::Display for MenuItem {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        let (euros, cents) = (self.price_cents / 100, self.price_cents % 100);
        write!(f, "{:<8} {euros}.{cents:02}", self.name)
    }
}

fn main() {
    let latte = MenuItem { name: String::from("Latte"), price_cents: 350 };
    println!("{latte}");
    let line: String = latte.to_string();
    println!("[{line}]");
}
```

```text
Latte    3.50
[Latte    3.50]
```

`Display` has one required method, `fmt`. It receives a **`Formatter`**, the place the text goes, and
`write!` writes into it with the same format strings as `println!`. It returns `fmt::Result`, which
says whether writing worked; `write!` already returns one, so it is the last expression. Rust can't
derive `Display`, because only you know how your type should look to a customer. Once it's there,
`to_string()` comes for free (the blanket implementation from lesson 8.3).

## Deriving the common traits

> **Key idea:** `#[derive(...)]` writes the **obvious** implementation for you.

```rust
// src/main.rs
use std::collections::HashMap;

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Default)]
struct Cents(u32);

#[derive(Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
enum Size {
    Small,
    Medium,
    Large,
}

fn main() {
    let mut prices = vec![Cents(350), Cents(220), Cents(280)];
    prices.sort();
    println!("{prices:?}");
    let a = Cents(340);
    let b = a;
    println!("{a:?} {b:?} equal: {}", a == b);
    println!("{:?} {}", Cents::default(), Size::Small < Size::Medium);

    let mut sold = HashMap::new();
    sold.insert(Size::Large, 2);
    sold.insert(Size::Large, 3);
    println!("{sold:?}");
}
```

```text
[Cents(220), Cents(280), Cents(350)]
Cents(340) Cents(340) equal: true
Cents(0) true
{Large: 3}
```

What each derived trait gives you:

| Trait | Allows |
|---|---|
| `Debug` | `{:?}` printing |
| `Clone` | `.clone()`, an explicit copy |
| `Copy` | copying on assignment, instead of moving |
| `PartialEq`, `Eq` | `==` and `!=` |
| `PartialOrd`, `Ord` | `<`, `>`, and `sort()` |
| `Hash` | use as a `HashMap` key (with `Eq`) |
| `Default` | `Type::default()`, a starting value |

The derived versions compare **field by field** in the order the fields are written, and enum
variants in the order they are listed: that's why `Size::Small < Size::Medium`. Inserting
`Size::Large` twice leaves one entry, with the newer value: equal keys are the same key. `Default` gives each
field its own default: `0` for numbers, an empty `String`, `false`.

The "partial" traits exist because of floating-point numbers: `f64` has `NaN` ("not a number"), which
isn't equal to anything, itself included. So `f64` is `PartialEq` and `PartialOrd`, but not `Eq` and
`Ord`, and a list of `f64` can't be sorted with `sort()`.

## Clone or Copy

> **Key idea:** **`Copy`** is only for small values with **no heap data**; everything else uses
> `Clone`.

`Cents(u32)` holds one number, so it can be `Copy`: `let b = a;` copies it, and `a` stays usable
(lesson 3.2). A type that owns a `String` can't be:

```rust
// src/main.rs
#[derive(Clone, Copy)]
struct MenuItem {
    name: String,
    price_cents: u32,
}

fn main() {}
```

```text
error[E0204]: the trait `Copy` cannot be implemented for this type
 --> src\main.rs:2:8
  |
1 | #[derive(Clone, Copy)]
  |                 ---- in this derive macro expansion
2 | struct MenuItem {
  |        ^^^^^^^^
3 |     name: String,
  |     ------------ this field does not implement `Copy`
```

Copying a `MenuItem` would have to copy its text on the heap, and Rust never does that silently.
Derive `Clone` alone, and write `.clone()` where you really want a copy.

## From and Into

> **Key idea:** **`From`** describes a conversion; **`Into`** comes for free with it.

```rust
// src/main.rs
#[derive(Debug)]
struct Cents(u32);

impl From<u32> for Cents {
    fn from(value: u32) -> Self {
        Cents(value)
    }
}

fn main() {
    let a = Cents::from(350);
    let b: Cents = 280.into();
    println!("{} and {} cents", a.0, b.0);
}
```

```text
350 and 280 cents
```

Implement `From<u32> for Cents` and you can write `Cents::from(350)`, and also `280.into()` wherever a
`Cents` is expected: the standard library implements `Into` for every pair that has `From`. You've
used this already: `String::from("Latte")` is `From<&str> for String`. Lesson 8.5 uses `From` to let
`?` convert errors.

## Common mistakes

- **Trying to derive `Display`.** It can't be derived; implement `fmt` yourself.
- **Deriving `Copy` on a type with a `String` or `Vec`.** Error E0204; derive `Clone` only.
- **Deriving `Hash` without `Eq`.** A `HashMap` key needs both.
- **Sorting a `Vec<f64>` with `sort()`.** `f64` isn't `Ord`; chapter 10 shows `sort_by` for this.
- **Implementing `Into` by hand.** Implement `From`; `Into` follows automatically.

## Going further

- *The Rust Programming Language*, [Appendix C: Derivable Traits](https://doc.rust-lang.org/book/appendix-03-derivable-traits.html)
- *Standard library*, [`std::fmt::Display`](https://doc.rust-lang.org/std/fmt/trait.Display.html),
  [`Clone`](https://doc.rust-lang.org/std/clone/trait.Clone.html) and
  [`From`](https://doc.rust-lang.org/std/convert/trait.From.html)

## Recap

- `Display` (for `{}`) is always written by hand: one `fmt` method using `write!`.
- `derive` can write `Debug`, `Clone`, `Copy`, `PartialEq`, `Eq`, `PartialOrd`, `Ord`, `Hash` and
  `Default`.
- Derived comparisons go field by field and variant by variant, in written order.
- `Copy` is only for types without heap data; otherwise derive `Clone` and call `.clone()`.
- Implement `From` and get `Into` for free.

**You now know the traits that connect your types to the rest of Rust.** Next, lesson 8.5 builds the
till's own error type.
