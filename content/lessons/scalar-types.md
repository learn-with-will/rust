---
slug: scalar-types
title: "Numbers, booleans and characters"
topic: basics
kind: concept
summary: "Rust's single-value types: integers of several sizes, floating-point numbers, bool and char, and why the till keeps prices in whole cents."
goal: "Pick an integer type, keep money in whole cents, explain integer overflow, convert with as, and use bool and char."
requires: [variables-and-mutability]
api: ["u32", "f64", "as"]
tags: [types, integers, floats, overflow, bool, char]
related: [tuples-and-arrays, strings, release-profiles]
---
## Why you need it

> **Key idea:** every value in Rust has a **type**, and the compiler must know it.

The till handles numbers all day: prices, quantities, change. If it adds two prices and gets
`0.30000000000000004` instead of `0.3`, or a counter suddenly jumps from 255 to 0, customers get
the wrong bill. Both happen in real programs when the wrong kind of number is used.

Rust makes you aware of what kind of value each variable holds. Most of the time it works the type
out itself; sometimes you write it. This lesson covers the **scalar** types: types that hold one
single value.

> **Type:** what kind of value something is (a whole number, a decimal number, true/false, a
> letter), which decides what you can do with it and how much memory it takes.

## Integers

> **Key idea:** whole numbers come in **sizes**, signed or unsigned.

An integer type's name tells you two things: `i` (signed: can be negative) or `u` (unsigned: zero
and up), and how many bits it uses.

| Size | Signed | Unsigned |
|---|---|---|
| 8 bits | `i8` | `u8` |
| 16 bits | `i16` | `u16` |
| 32 bits | `i32` | `u32` |
| 64 bits | `i64` | `u64` |
| 128 bits | `i128` | `u128` |
| computer's word size | `isize` | `usize` |

More bits means a bigger range: a `u8` holds 0 to 255, a `u32` 0 to 4,294,967,295. `usize` has the
size of a memory address on your computer: 64 bits on a 64-bit computer. Rust uses it for lengths
and positions, which is why `.len()` gave a `usize` in lesson 2.1.

When you don't say, a whole number like `let cups = 2;` is an `i32`. You choose another type by
writing it: `let stock: u32 = 40;`. In long numbers, `_` makes them readable: `1_000_000`.

## Money in whole cents

> **Key idea:** the till stores prices as **integers in cents**, never as decimal numbers.

```rust
// src/main.rs
fn main() {
    let latte: u32 = 350;
    let scone: u32 = 280;
    let total = latte + scone;
    println!("Total: {total} cents");
    println!("Total: {}.{:02} euros", total / 100, total % 100);
}
```

```text
Total: 630 cents
Total: 6.30 euros
```

`/` on integers divides and drops the remainder (630 / 100 is 6); `%` gives the remainder (30). In
`println!`, each `{}` is filled with the next value after the text, and `{:02}` prints at least two
digits, padding with a zero, so 5 cents prints as `05`.

Why not store `3.50` directly? Because decimal numbers in computers are approximations:

```rust
// src/main.rs
fn main() {
    let a = 0.1;
    let b = 0.2;
    println!("{}", a + b);
    println!("{}", a + b == 0.3);
}
```

```text
0.30000000000000004
false
```

> **Floating-point number:** a number with a fractional part, stored in binary as an
> approximation. Rust has `f32` and `f64`; `f64` is the default.

Most decimal fractions, like 0.1, can't be stored exactly in binary, so small errors appear and
`==` comparisons fail. For measurements, an `f64` is fine. For money, count whole cents.

## Overflow

> **Key idea:** a value that doesn't fit its type is an **overflow**, and Rust doesn't let it pass
> silently in a debug build.

```rust
// src/main.rs
fn main() {
    let cups: u8 = 255 + 1;
    println!("{cups}");
}
```

```text
error: this arithmetic operation will overflow
 --> src\main.rs:2:20
  |
2 |     let cups: u8 = 255 + 1;
  |                    ^^^^^^^ attempt to compute `u8::MAX + 1_u8`, which would overflow
  |
  = note: `#[deny(arithmetic_overflow)]` on by default
```

Here the compiler saw the problem in advance. Usually the numbers only exist while the program
runs (a quantity typed by a customer). Then the result depends on the build:

- In a normal **debug** build (`cargo run`), the program stops with the message
  `attempt to add with overflow`. Stopping like this is called a *panic*; lesson 6.1 covers it.
- In a **release** build (`--release`), the value **wraps around**: for a `u8`, 255 + 1 becomes 0.

When you want a particular behaviour, say so with a **method**: a function you call with a dot after
a value, like `.len()` in lesson 2.1 (lesson 4.2 explains methods fully):

```rust
// src/main.rs
fn main() {
    let cups: u8 = 250;
    println!("{}", cups.wrapping_add(10));
    println!("{}", cups.saturating_add(10));
}
```

```text
4
255
```

`wrapping_add` wraps on purpose (250 + 10 goes past 255 and comes round to 4). `saturating_add`
stops at the largest value. There are also `checked_add` and `overflowing_add`, which tell you that
an overflow happened; they need ideas from chapter 4.

> **You might think:** an integer overflow always crashes a Rust program.
> **Actually:** only debug builds check for it. Release builds wrap around, unless you change that
> setting (lesson 12.1) or use the methods above.

## Converting with as

> **Key idea:** Rust **never** converts between number types by itself; you write `as`.

```rust
// src/main.rs
fn main() {
    let total: u32 = 630;
    let people: u32 = 4;
    println!("Each pays {} cents", total / people);
    println!("Left over: {} cents", total % people);
    let exact = total as f64 / people as f64;
    println!("Exact share: {exact} cents");
}
```

```text
Each pays 157 cents
Left over: 2 cents
Exact share: 157.5 cents
```

`total / people` is integer division, so the half cent disappears. `total as f64` turns the
`u32` into an `f64` first. Without `as`, adding a `u32` to an `f64` is a compile error: Rust
doesn't guess which type you wanted.

## Booleans and characters

> **Key idea:** `bool` is **true or false**; `char` is **one** Unicode character.

```rust
// src/main.rs
fn main() {
    let is_member: bool = true;
    let size = 'M';
    let cup = '☕';
    println!("{is_member} {size} {cup}");
}
```

```text
true M ☕
```

A `bool` is used for decisions (lesson 2.5). A `char` is written in **single** quotes, and holds
any one Unicode character: letters, `é`, Chinese characters, emoji. Each `char` takes 4 bytes.
Text in double quotes, like `"Latte"`, is a string, not a `char`; chapter 5 covers text.

## Common mistakes

- **Storing money in `f64`.** Small rounding errors add up and comparisons fail. Use cents in an
  integer type.
- **Mixing number types.** `u32 + i32` or `u32 + f64` doesn't compile; convert one side with `as`.
- **Relying on debug-only overflow checks.** A release build wraps silently; use a big enough type
  or `checked_`/`saturating_` methods.
- **Using double quotes for a `char`.** `"M"` is a string; `'M'` is a character.

## Going further

- *The Rust Programming Language*, [Data Types](https://doc.rust-lang.org/book/ch03-02-data-types.html)
- *Standard library*, [`u32`](https://doc.rust-lang.org/std/primitive.u32.html),
  [`f64`](https://doc.rust-lang.org/std/primitive.f64.html) and
  [`char`](https://doc.rust-lang.org/std/primitive.char.html)

## Recap

- Integers are `i` (signed) or `u` (unsigned) with 8 to 128 bits, plus `isize`/`usize`; the default
  is `i32`.
- Keep money as whole cents in an integer; floats like `f64` are approximations.
- Overflow panics in debug builds and wraps in release builds; methods like `saturating_add` make
  the choice explicit.
- `as` converts between number types; Rust never converts by itself.
- `bool` is `true` or `false`; `char` is one Unicode character in single quotes, 4 bytes.

**You now know Rust's single-value types and how the till handles money.** Next, lesson 2.3
groups values together in tuples and arrays.
