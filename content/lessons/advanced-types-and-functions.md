---
slug: advanced-types-and-functions
title: "Advanced types and functions"
topic: advanced-features
kind: concept
summary: "Type aliases, the never type ! (fully stable since Rust 1.100), dynamically sized types and ?Sized, function pointers, and returning closures."
goal: "Write type aliases, explain the never type and why continue fits any type, accept unsized types with ?Sized, pass function pointers, and return closures."
requires: [advanced-traits, closures, trait-objects]
api: ["type Alias = ...", "fn f() -> !", "fn(u32) -> u32"]
tags: [types, never-type, sized, function-pointers, closures]
related: [advanced-traits, closures, trait-objects]
---
## Why you need it

> **Key idea:** a handful of type-system details explain error messages and signatures you'll meet in
> real Rust code.

Library signatures are full of things like `T: ?Sized`, `-> !` and `fn(&str) -> bool`. You can use
Rust a long time without writing them, but not without reading them. Each section here is short.

## Type aliases

> **Key idea:** `type Name = Type;` gives an existing type a **second name**; it's not a new type.

```rust
// src/main.rs
type Cents = u32;
type Menu = Vec<(&'static str, Cents)>;

fn cheapest(menu: &Menu) -> Cents {
    menu.iter().map(|(_, price)| *price).min().unwrap_or(0)
}

fn main() {
    let menu: Menu = vec![("espresso", 250), ("latte", 350)];
    let grams: u32 = 18;
    println!("Cheapest: {} cents", cheapest(&menu));
    println!("Mixed up: {}", cheapest(&menu) + grams);
}
```

```text
Cheapest: 250 cents
Mixed up: 268
```

Aliases shorten long types: `std::io::Result<T>` is an alias for `Result<T, std::io::Error>`. But
`Cents` **is** `u32`, so adding grams to cents compiles. To make the compiler stop that, use a newtype
(lesson 18.1) instead.

## The never type

> **Key idea:** **`!`** is the type of expressions that **never produce a value**: `panic!`, `return`,
> `continue`, `break`, an endless `loop`.

```rust
// src/main.rs
fn closed(reason: &str) -> ! {
    panic!("the café is closed: {reason}");
}

fn main() {
    let mut total = 0;
    for text in ["2", "two", "3"] {
        let cups: u32 = match text.parse() {
            Ok(n) => n,
            Err(_) => continue,
        };
        total += cups;
    }
    println!("{total} cups");
    if total > 100 {
        closed("out of milk");
    }
}
```

```text
5 cups
```

`closed` is declared `-> !`: it never returns. In the `match`, the arms must have one type: `Ok(n)` gives
a `u32` and `Err(_) => continue` gives `!`. A value of type `!` can never exist, so `!` fits wherever any
type is expected, and the `match` is a `u32`. That's also why `let ... else` needs an `else` that
diverges (lesson 4.5), and why `panic!` works in any branch.

For years `!` could only be written as a function's return type. Since **Rust 1.100** it's a full type
you can name anywhere, for example `Vec<!>`; the standard library's `Infallible` ("an error that can't
happen") is now an alias for it.

## Dynamically sized types and Sized

> **Key idea:** some types have **no size known when compiling**, so they only live behind pointers.

`str` (the text itself, not `&str`), slices `[T]` and trait objects `dyn Trait` are **dynamically sized
types**: one `str` might be 5 bytes, another 500. You've always used them behind a pointer, `&str`,
`&[u32]`, `Box<dyn Priced>`, which stores the size or a vtable next to the address.

Generic functions get an invisible bound: `fn f<T>(x: T)` means `T: Sized`, a type with a known size.
To accept unsized types too, through a reference, opt out with `?Sized`:

```rust
// src/main.rs
use std::fmt::Display;

fn framed<T: ?Sized + Display>(value: &T) {
    println!("[ {value} ]");
}

fn main() {
    framed("flat white");
    framed(&350);
}
```

```text
[ flat white ]
[ 350 ]
```

`framed("flat white")` passes a `&str`, so `T` is `str`, which only compiles because of `?Sized`.

## Function pointers

> **Key idea:** a plain function can be passed around as a value of type **`fn(Args) -> Ret`**.

```rust
// src/main.rs
fn add_milk(price: u32) -> u32 {
    price + 50
}

fn double_shot(price: u32) -> u32 {
    price + 70
}

fn apply(rules: &[fn(u32) -> u32], price: u32) -> u32 {
    rules.iter().fold(price, |p, rule| rule(p))
}

fn main() {
    println!("{}", apply(&[add_milk, double_shot], 300));
}
```

```text
420
```

`fn(u32) -> u32` (lower-case `fn`) is a type: a pointer to a function. Function pointers implement all
three closure traits (lesson 10.1), so they can be passed where a closure is expected. Closures that
capture nothing can be turned into function pointers too.

## Returning closures

> **Key idea:** return a closure as **`impl Fn`**, or as **`Box<dyn Fn>`** when the concrete closure
> varies.

```rust
// src/main.rs
fn percent_off(percent: u32) -> impl Fn(u32) -> u32 {
    move |price| price * (100 - percent) / 100
}

fn rule_for(member: bool) -> Box<dyn Fn(u32) -> u32> {
    if member {
        Box::new(percent_off(10))
    } else {
        Box::new(|price| price)
    }
}

fn main() {
    println!("{} {}", percent_off(20)(350), rule_for(true)(350));
}
```

```text
280 315
```

Every closure has its own anonymous type, so `impl Fn` (lesson 8.3) is the way to return one.
`rule_for` returns one of two **different** closures, so it boxes them as trait objects (lesson 17.1).

## Common mistakes

- **Expecting a type alias to catch mix-ups.** It's the same type; use a newtype for that.
- **Thinking `-> !` means "returns nothing".** That's `()`; `!` means it never returns at all.
- **Passing `&str` to `fn f<T: Display>(x: &T)`.** `T` would be `str`; add `?Sized`.
- **Returning two different closures as `impl Fn`.** Box them: `Box<dyn Fn(...)>`.

## Going further

- *The Rust Programming Language*, [Advanced Types](https://doc.rust-lang.org/book/ch20-03-advanced-types.html)
  and [Advanced Functions and Closures](https://doc.rust-lang.org/book/ch20-04-advanced-functions-and-closures.html)
- [Announcing Rust 1.100.0](https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/) (the never type)
- *Standard library*, [`never` type](https://doc.rust-lang.org/std/primitive.never.html) and
  [`Sized`](https://doc.rust-lang.org/std/marker/trait.Sized.html)

## Recap

- `type Alias = Type;` adds a name, not a new type.
- `!` is the type of expressions that never finish; it fits any type, and since Rust 1.100 can be named
  anywhere.
- `str`, `[T]` and `dyn Trait` are dynamically sized; generics assume `Sized` unless you write `?Sized`.
- `fn(u32) -> u32` is a function pointer type.
- Return closures as `impl Fn(...)`, or as `Box<dyn Fn(...)>` when they differ.

**You now know Rust's advanced types and function types.** Next, lesson 18.3 writes code that writes
code: macros.
