---
slug: generics
title: "Generics"
topic: generics-and-traits
kind: concept
summary: "Write a function, struct or method once for many types with type parameters like <T>, and see why generic code costs nothing at run time."
goal: "Replace duplicated functions with one generic function, define generic structs and methods, and explain monomorphization in plain words."
requires: [cafe-till, slices, structs]
api: ["<T>", "impl<T>", "Option<T>"]
tags: [generics, type-parameters, monomorphization]
related: [traits, trait-bounds, trait-objects]
---
## Why you need it

> **Key idea:** a **generic** function is written once and works for **many types**.

The till has a function that finds the cheapest price in a list of `u32` cents. The stock screen
wants the same thing for drink names (the first one in alphabetical order), and the kitchen for
temperatures in `f64`. Three functions with the same body and different types: copy, paste, and
three places to fix every bug.

You've already used generic types without writing any: `Vec<T>`, `Option<T>` and `Result<T, E>` work
with any `T`. This lesson shows how to write your own.

> **Generics:** code with **type parameters**, placeholders such as `T` that stand for a concrete type
> chosen where the code is used.

## A generic function

> **Key idea:** `fn name<T>(...)` declares a **type parameter** `T` the function can use like a type.

A first try at "the smallest value in any list":

```rust
// src/main.rs
fn smallest<T>(list: &[T]) -> &T {
    let mut smallest = &list[0];
    for item in list {
        if item < smallest {
            smallest = item;
        }
    }
    smallest
}

fn main() {
    println!("{}", smallest(&[350, 280, 220]));
    println!("{}", smallest(&["tea", "latte", "mocha"]));
}
```

```text
error[E0369]: binary operation `<` cannot be applied to type `&T`
 --> src\main.rs:4:17
  |
4 |         if item < smallest {
  |            ---- ^ -------- &T
  |            |
  |            &T
  |
help: consider restricting type parameter `T` with trait `PartialOrd`
  |
1 | fn smallest<T: std::cmp::PartialOrd>(list: &[T]) -> &T {
  |              ++++++++++++++++++++++
```

The compiler is right: `T` could be *any* type, including ones that can't be compared with `<`. It
checks a generic function once, for every possible `T`. The help line shows the fix: promise that
`T` can be compared. `PartialOrd` is a **trait**, the standard library's name for "can be compared
with `<` and `>`"; traits come in lesson 8.2, and `T: Trait` in lesson 8.3.

```rust
// src/main.rs
fn smallest<T: PartialOrd>(list: &[T]) -> &T {
    let mut smallest = &list[0];
    for item in list {
        if item < smallest {
            smallest = item;
        }
    }
    smallest
}

fn main() {
    println!("{}", smallest(&[350, 280, 220]));
    println!("{}", smallest(&["tea", "latte", "mocha"]));
    println!("{}", smallest(&[92.5, 88.0, 90.1]));
}
```

```text
220
latte
88
```

One function, three types: `u32` prices, `&str` names (compared alphabetically), `f64` temperatures.
At each call, Rust works out what `T` is from the arguments. (`88.0` prints as `88`: that's how
`{}` shows an `f64` with nothing after the point.)

## Generic structs

> **Key idea:** a struct can have type parameters too, for fields whose type **varies**.

```rust
// src/main.rs
struct Labeled<T> {
    label: String,
    value: T,
}

impl<T> Labeled<T> {
    fn label(&self) -> &str {
        &self.label
    }
}

impl Labeled<u32> {
    fn euros(&self) -> String {
        format!("{}.{:02}", self.value / 100, self.value % 100)
    }
}

fn main() {
    let price = Labeled { label: String::from("Latte"), value: 350 };
    let milk = Labeled { label: String::from("Milk temperature"), value: 65.5 };
    println!("{}: {} euros", price.label(), price.euros());
    println!("{}: {}", milk.label(), milk.value);
}
```

```text
Latte: 3.50 euros
Milk temperature: 65.5
```

- `struct Labeled<T>` declares the parameter; the field `value: T` uses it. `price` is a
  `Labeled<u32>`, `milk` a `Labeled<f64>`.
- `impl<T> Labeled<T>` defines methods for **every** `Labeled`, whatever `T` is. The `<T>` after
  `impl` declares the parameter for the block.
- `impl Labeled<u32>` defines methods only for `Labeled<u32>`: `milk.euros()` wouldn't compile, which
  is right, since a temperature isn't money.

Enums work the same way, and you know two already: `enum Option<T> { Some(T), None }` and
`enum Result<T, E> { Ok(T), Err(E) }`. A type can have several parameters, like `Result`'s `T` and `E`.

## Generics cost nothing at run time

> **Key idea:** the compiler **copies** generic code for each concrete type it is used with.

When Rust compiles `smallest`, it looks at every call and writes a separate copy for each type used:
one `smallest` for `u32`, one for `&str`, one for `f64`, exactly as if you had written three
functions by hand. This is called **monomorphization** ("turning into a single form").

> **You might think:** generic code is slower, because it has to work out the type while running.
> **Actually:** every generic call is turned into code for **one specific type** when compiling, so it
> runs as fast as hand-written code. The cost is a little more compile time and program size.

## Common mistakes

- **Using an operation the type parameter doesn't promise.** `<` on a plain `T` fails; add a bound
  like `T: PartialOrd`, as the help line says.
- **Forgetting `<T>` after `impl`.** `impl Labeled<T>` without `impl<T>` makes Rust look for a real
  type called `T`.
- **Mixing types in one call.** `smallest(&[350, 2.5])` fails: one list has one `T`.
- **Making everything generic.** Use generics when you really have several types; one type is
  simpler.

## Going further

- *The Rust Programming Language*, [Generic Data Types](https://doc.rust-lang.org/book/ch10-01-syntax.html)
- *Rust by Example*, [Generics](https://doc.rust-lang.org/rust-by-example/generics.html)

## Recap

- Generics let one function, struct, enum or method work with many types: `fn f<T>(x: T)`.
- The compiler checks generic code for every possible `T`, so operations need bounds such as
  `T: PartialOrd`.
- `impl<T> Type<T>` adds methods for every `T`; `impl Type<u32>` only for one.
- `Option<T>` and `Result<T, E>` are generic enums.
- Monomorphization makes generic code as fast as hand-written code.

**You now know how to write code once for many types.** Next, lesson 8.2 defines shared behaviour of
your own with traits.
