---
slug: functions
title: "Functions"
topic: basics
kind: concept
summary: "Write functions with typed parameters and return values, and learn the rule that makes a missing or extra semicolon matter: statements vs. expressions."
goal: "Define functions with parameters and a return type, return the last expression of a block, and fix the mismatched-types error from an extra semicolon."
requires: [scalar-types, tuples-and-arrays]
api: ["fn", "->", "return"]
tags: [functions, parameters, return-values, expressions, statements, comments]
related: [control-flow, ownership, closures]
---
## Why you need it

> **Key idea:** a function gives a piece of work a **name**, so you can use it again and again.

The till prints prices in many places: on the menu, on each order line, on the receipt. It
computes the price of a drink with milk for lattes, teas and flat whites. Copying the same lines
into every place means that a change (milk now costs 60 cents) must be made everywhere, and one
place is always forgotten.

A function holds that work once. You've already written one: `main`, where every program starts.

## Defining and calling functions

> **Key idea:** `fn name(parameters) { body }` **defines** a function; `name(values)` **calls** it.

```rust
// src/main.rs
fn main() {
    print_welcome();
    print_price("Latte", 350);
}

fn print_welcome() {
    println!("Welcome to Corner Café!");
}

fn print_price(name: &str, cents: u32) {
    println!("{name}: {cents} cents");
}
```

```text
Welcome to Corner Café!
Latte: 350 cents
```

- **Names** of functions and variables are written in `snake_case`: lower case, words joined by
  `_`.
- **Order doesn't matter.** `main` calls functions defined below it; Rust only needs them to exist
  somewhere it can see.
- **Parameters need types.** In `print_price(name: &str, cents: u32)`, every parameter has a name
  and a type. Rust never guesses them in a function's signature, so the compiler can give clear
  errors everywhere the function is used.

> **Parameter:** a variable in a function's definition that receives a value when the function is
> called. The value passed in, such as `350`, is called an **argument**.

## Return values

> **Key idea:** `-> type` declares what a function **gives back**.

```rust
// src/main.rs
fn price_with_milk(price: u32) -> u32 {
    price + 50
}

fn main() {
    let tea = price_with_milk(220);
    println!("Tea with milk: {tea} cents");
}
```

```text
Tea with milk: 270 cents
```

`-> u32` says the function returns a `u32`. And the body has no `return` keyword: the function
returns the value of its **last expression**, `price + 50`, which has **no semicolon**. To
understand why the semicolon matters so much, you need two words.

## Statements and expressions

> **Key idea:** an **expression** produces a value; a **statement** does something and produces
> none.

> **Expression:** code that evaluates to a value, such as `350`, `price + 50`, or a function call.
> **Statement:** an instruction that doesn't produce a value, such as `let total = 5;`.

Adding a semicolon to the end of an expression turns it into a statement: the value is thrown
away. And a block `{ ... }` is itself an expression: its value is the value of its last
expression, if that has no semicolon.

```rust
// src/main.rs
fn main() {
    let total = {
        let latte = 350;
        let scone = 280;
        latte + scone
    };
    println!("Total: {total}");
}
```

```text
Total: 630
```

The block runs two statements, then produces `latte + scone`, and that value goes into `total`.
A function's body is exactly such a block. Now see what one extra character does:

```rust
// src/main.rs
fn price_with_milk(price: u32) -> u32 {
    price + 50;
}

fn main() {
    let tea = price_with_milk(220);
    println!("Tea with milk: {tea} cents");
}
```

```text
error[E0308]: mismatched types
 --> src\main.rs:1:35
  |
1 | fn price_with_milk(price: u32) -> u32 {
  |    ---------------                ^^^ expected `u32`, found `()`
  |    |
  |    implicitly returns `()` as its body has no tail or `return` expression
2 |     price + 50;
  |               - help: remove this semicolon to return this value
```

With the semicolon, `price + 50;` is a statement, so the body ends without a value. A body with no
value produces `()`, the unit type from lesson 2.3, which means "nothing". The signature promised a
`u32`, hence `expected u32, found ()`. The help line points at the semicolon to remove.

> **You might think:** the semicolon is just punctuation, like in other languages.
> **Actually:** in Rust it **changes the meaning**: with it, a line is a statement and gives no
> value; without it, the line is the block's value.

There is also a `return` keyword: `return price + 50;` leaves the function at once with that value.
You'll use it to leave a function early (lesson 6.2); for the normal last value, Rust code leaves
it out.

## Functions without a return type

A function with no `->`, like `print_welcome`, returns `()`. Calling it is still an expression,
but its value is "nothing", so there's no point storing it.

## Comments

> **Key idea:** `//` starts a **comment**: text for people, which the compiler skips.

```rust
// src/main.rs
// Prices are in cents, never in euros (lesson 2.2).
fn price_with_milk(price: u32) -> u32 {
    price + 50 // milk costs 50 cents
}

fn main() {
    println!("{}", price_with_milk(340));
}
```

```text
390
```

A comment runs to the end of the line. Comments that start with three slashes, `///`, are
documentation comments: Rust can turn them into web pages, and even test the examples in them
(lesson 11.2).

## Common mistakes

- **An extra `;` after the last line.** You get `expected u32, found ()` and a help line to remove
  it.
- **Forgetting parameter types.** Every parameter needs `name: type`.
- **Forgetting the return type.** A function without `->` returns `()`, so its result can't be used
  as a number.
- **Using camelCase.** `priceWithMilk` compiles, but the compiler warns that function names
  should be snake case.

## Going further

- *The Rust Programming Language*, [Functions](https://doc.rust-lang.org/book/ch03-03-how-functions-work.html)
  and [Comments](https://doc.rust-lang.org/book/ch03-04-comments.html)
- *The Rust Reference*, [Statements and expressions](https://doc.rust-lang.org/reference/statements-and-expressions.html)

## Recap

- `fn name(param: Type) -> Type { ... }` defines a function; every parameter needs a type.
- A function returns the value of its last expression, written without a semicolon.
- Expressions produce values; statements, including anything ending in `;`, don't.
- A block `{ ... }` is an expression whose value is its last expression.
- `//` starts a comment; `///` starts a documentation comment.

**You now know how to split the till's work into functions.** Next, lesson 2.5 makes decisions and
repeats work with `if` and loops.
