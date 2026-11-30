---
slug: custom-error-types
title: "Custom error types"
topic: generics-and-traits
kind: concept
summary: "Replace String errors with an OrderError enum: Display for messages, std::error::Error, From so ? converts other errors, and Box<dyn Error> in main."
goal: "Define an error enum, implement Display and Error for it, let ? convert errors through From, and decide on an error's kind with match."
requires: [standard-traits, result-and-question-mark]
api: ["enum OrderError", "impl std::error::Error", "impl From<E>"]
tags: [errors, result, traits, from]
related: [result-and-question-mark, cafe-cli, trait-objects]
---
## Why you need it

> **Key idea:** an error **type** lets code react to **what** went wrong, not just print it.

The till from lesson 6.3 returns errors as `String`s: "mocha is not on the menu", "only 2 mocha left
today". That's fine for showing a message, but code can't do much with a sentence. When stock runs
out, the till should offer the cups that are left; when the drink doesn't exist, it should show the
menu. With a `String`, the only way to tell the cases apart is to search the text, which breaks the
day someone rewords a message.

An enum with one variant per kind of failure solves it: the variants are for code, and the `Display`
implementation turns them into sentences for people.

## An error enum

> **Key idea:** one **variant per kind of failure**, each carrying the details.

```rust
// src/main.rs
use std::fmt;
use std::num::ParseIntError;

#[derive(Debug)]
enum OrderError {
    NotOnMenu(String),
    BadQuantity(ParseIntError),
    TooMany { asked: u32, left: u32 },
}

impl fmt::Display for OrderError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            OrderError::NotOnMenu(name) => write!(f, "{name} is not on the menu"),
            OrderError::BadQuantity(error) => write!(f, "bad number of cups: {error}"),
            OrderError::TooMany { asked, left } => write!(f, "asked for {asked}, only {left} left"),
        }
    }
}

impl std::error::Error for OrderError {}
```

Three steps make it a proper error type:

- **The enum** lists the failures. `BadQuantity` keeps the original `ParseIntError`, so no detail is
  lost.
- **`Display`** (lesson 8.4) gives each variant a message for people.
- **`impl std::error::Error for OrderError {}`** marks it as an error. `Error` has only methods with
  defaults, so the block can be empty; it requires `Debug` and `Display`, which the type has.

## Letting ? convert errors

> **Key idea:** with `From<ParseIntError> for OrderError`, the **`?`** operator converts the error for
> you.

```rust
// src/main.rs (continued)
impl From<ParseIntError> for OrderError {
    fn from(error: ParseIntError) -> Self {
        OrderError::BadQuantity(error)
    }
}

fn cups_for(name: &str, cups_text: &str) -> Result<u32, OrderError> {
    if name != "latte" && name != "tea" {
        return Err(OrderError::NotOnMenu(name.to_string()));
    }
    let cups: u32 = cups_text.parse()?;
    let left = 3;
    if cups > left {
        return Err(OrderError::TooMany { asked: cups, left });
    }
    Ok(cups)
}
```

`cups_text.parse()` fails with a `ParseIntError`, but `cups_for` returns `OrderError`. Lesson 6.2
said that `?` returns the error from the function; more exactly, it first passes the error through
`From::from`, converting it to the function's error type. Because `From<ParseIntError>` is
implemented, the `?` just works. Without that `impl`, the line wouldn't compile.

## Box<dyn Error> in main

> **Key idea:** `Box<dyn Error>` holds **any** error type, which suits `main`.

```rust
// src/main.rs (continued)
fn first_order() -> Result<(), Box<dyn std::error::Error>> {
    let cups = cups_for("tea", "5")?;
    println!("{cups} tea");
    Ok(())
}
```

Because `OrderError` implements `Error`, `?` can also turn it into a `Box<dyn Error>`, the "any error"
type from lesson 6.2: here the `TooMany` error from `cups_for` becomes a boxed error. That's convenient at the top of a program, where errors of many types are only
reported, not handled. The price: the caller can no longer `match` on the variants without extra
work. Lesson 17.1 explains `dyn`.

A rule of thumb: **libraries** return their own error enums, so callers can react to each case;
**applications** often use `Box<dyn Error>` at the top, where an error just gets reported.

## Reacting to the kind of error

> **Key idea:** `match` on the **variant** to decide, and use `{}` to explain.

```rust
// src/main.rs (continued)
fn main() {
    let lines = [("latte", "2"), ("cocoa", "1"), ("tea", "two"), ("tea", "5")];
    for (name, cups) in lines {
        match cups_for(name, cups) {
            Ok(cups) => println!("OK: {cups} {name}"),
            Err(OrderError::TooMany { left, .. }) => println!("Shall I make {left} {name}?"),
            Err(error) => println!("Sorry: {error}"),
        }
    }
    if let Err(error) = first_order() {
        println!("First order failed: {error}");
    }
}
```

```text
OK: 2 latte
Sorry: cocoa is not on the menu
Sorry: bad number of cups: invalid digit found in string
Shall I make 3 tea?
First order failed: asked for 5, only 3 left
```

The second arm matches only `TooMany` and takes out `left`; `..` means "ignore the other fields"
(lesson 17.2 covers it). Every other error falls through to the last arm and is printed with its
`Display` message. No text is searched anywhere: the till decides on the variant. The last line shows that a boxed
error still prints its `Display` message.

## Common mistakes

- **Returning `String` errors from a library.** Callers can't tell the cases apart; use an enum.
- **Forgetting `From` for `?`.** Without `impl From<ParseIntError> for OrderError`, `?` on a parse
  can't convert, and the function doesn't compile.
- **Throwing away the original error.** Keep it in the variant (`BadQuantity(ParseIntError)`) so the
  message can show it.
- **Matching on `error.to_string()`.** Match on the variants; messages are for people.

## Going further

- *The Rust Programming Language*, [Recoverable Errors with Result: where ? can be used](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html#a-shortcut-for-propagating-errors-the--operator)
- *Standard library*, [`std::error::Error`](https://doc.rust-lang.org/std/error/trait.Error.html)
- *Rust by Example*, [Defining an error type](https://doc.rust-lang.org/rust-by-example/error/multiple_error_types/define_error_type.html)

## Recap

- An error enum has one variant per kind of failure, carrying its details.
- `Display` gives the messages; an empty `impl std::error::Error` makes it a standard error.
- `?` converts errors through `From`, so implement `From<OtherError>` for your type.
- Code reacts with `match` on variants; people read the `Display` text.
- `Box<dyn Error>` holds any error, handy at the top of an application.

**You've finished chapter 8: the till can now share code between types and report errors
properly.** Next, chapter 9 explains how Rust checks references: lifetimes.
