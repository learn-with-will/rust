---
slug: result-and-question-mark
title: "Result and the ? operator"
topic: error-handling
kind: concept
summary: "Handle errors the program should survive: Result<T, E>, match on Ok and Err, unwrap and expect, passing errors up with ?, and main returning a Result."
goal: "Handle a Result with match, ask again instead of crashing, return Result from your own functions, pass errors up with ?, and let main return a Result."
requires: [panics, match, if-let-and-let-else]
api: ["Result", "?", "Ok / Err"]
tags: [result, errors, question-mark, error-handling]
related: [custom-error-types, cafe-till, arguments-files-and-exit-codes]
---
## Why you need it

> **Key idea:** an operation that can fail returns a **`Result`**: either the value, or an error
> that says what went wrong.

In lesson 2.6 the price calculator crashed when a customer typed "two". Typing the wrong thing isn't
a bug in the program, it's a normal day at the counter, and the till should say "please type a
number" and ask again. To do that, the code needs to *see* the failure as a value it can act on,
instead of a panic.

The standard library defines that value as an enum, like `Option` (lesson 4.3):

```rust
enum Result<T, E> {
    Ok(T),
    Err(E),
}
```

> **Result:** the standard enum for an operation that can fail: `Ok(value)` on success, `Err(error)`
> on failure. `T` is the value's type and `E` the error's type.

## Handling a Result with match

> **Key idea:** `match` on **`Ok`** and **`Err`**, and the compiler makes sure both are handled.

`parse` returns a `Result`. Until now `expect` hid that; here it is in the open:

```rust
// src/main.rs
fn main() {
    for text in ["3", "two"] {
        let result: Result<u32, _> = text.parse();
        match result {
            Ok(cups) => println!("{cups} cups"),
            Err(error) => println!("Can't read {text:?}: {error}"),
        }
    }
}
```

```text
3 cups
Can't read "two": invalid digit found in string
```

`Result<u32, _>` says "a `u32` on success"; the `_` lets Rust fill in the error type, which `parse`
decides. The `Err` arm gets the error value, and printing it with `{}` gives a readable message.
`{text:?}` prints the text with quotes around it.

## Asking again instead of crashing

Here is the price calculator's `read_number` from lesson 2.6, now with a loop that keeps asking
until it gets a number:

```rust
// src/main.rs (reads the keyboard)
use std::io;

fn read_number(question: &str) -> u32 {
    loop {
        println!("{question}");
        let mut line = String::new();
        io::stdin()
            .read_line(&mut line)
            .expect("Failed to read line");
        match line.trim().parse() {
            Ok(number) => return number,
            Err(error) => println!("Please type a whole number ({error})"),
        }
    }
}

fn main() {
    let cups = read_number("How many cups?");
    println!("{cups} cups coming up");
}
```

```text
How many cups?
two
Please type a whole number (invalid digit found in string)
How many cups?
3
3 cups coming up
```

`return number` leaves the loop and the function with the value. The `expect` on `read_line` stays:
failing to read the keyboard at all is not something the till can fix by asking again.

## unwrap and expect

> **Key idea:** `unwrap` and `expect` turn a `Result` into its value **or a panic**.

`result.unwrap()` gives the `Ok` value and panics on `Err`; `result.expect("message")` does the same
with your message (lesson 6.1). They are fine in examples and in places where an error really means
a bug. Everywhere else, handle the `Err`.

## Returning a Result

> **Key idea:** a function that can fail **returns** a `Result`, and lets its caller decide.

```rust
// src/main.rs
fn cups_from(text: &str) -> Result<u32, String> {
    let cups: u32 = match text.trim().parse() {
        Ok(number) => number,
        Err(_) => return Err(format!("{text:?} is not a number")),
    };
    if cups == 0 || cups > 20 {
        return Err(format!("{cups} cups is not a valid order"));
    }
    Ok(cups)
}

fn main() {
    for text in ["2", "lots", "50"] {
        match cups_from(text) {
            Ok(cups) => println!("OK: {cups}"),
            Err(message) => println!("Error: {message}"),
        }
    }
}
```

```text
OK: 2
Error: "lots" is not a number
Error: 50 cups is not a valid order
```

`cups_from` doesn't print or panic: it returns `Ok(cups)` or an `Err` with a message, and `main`
decides what to do with it. A `String` as the error type is the simplest choice; lesson 8.5 builds a
proper error type.

## The ? operator

> **Key idea:** `?` after a `Result` means "give me the value, or **return the error** from this
> function right now".

Passing errors up is so common that Rust has one character for it:

```rust
// src/main.rs
use std::num::ParseIntError;

fn total_cents(cups_text: &str, price_cents: u32) -> Result<u32, ParseIntError> {
    let cups: u32 = cups_text.trim().parse()?;
    Ok(cups * price_cents)
}

fn main() {
    println!("{:?}", total_cents("2", 350));
    println!("{:?}", total_cents("lots", 350));
}
```

```text
Ok(700)
Err(ParseIntError { kind: InvalidDigit })
```

`parse()?` does what this `match` would do:

```rust
match cups_text.trim().parse() {
    Ok(cups) => cups,
    Err(error) => return Err(error),
}
```

So `?` can only be used in a function that itself returns a `Result` (or an `Option`, below), and the
error must fit the function's error type: `parse` gives a `ParseIntError`, which is exactly what
`total_cents` returns. (`?` can also convert one error type into another; lesson 8.5 shows how.)

`?` works on `Option` too, in functions that return an `Option`: `order.first()?` gives the first
line, or returns `None` at once if the order is empty.

## main returning a Result

> **Key idea:** when `main` returns `Result<(), ...>`, `?` works in `main`, and an error **ends the
> program** with exit code 1.

```rust
// src/main.rs
use std::error::Error;

fn main() -> Result<(), Box<dyn Error>> {
    let cups: u32 = "two".parse()?;
    println!("{cups} cups");
    Ok(())
}
```

```text
Error: ParseIntError { kind: InvalidDigit }
```

The program stops at the `?`, prints the error and exits with code 1 instead of the panic's 101.
`Box<dyn Error>` means "any kind of error" (lessons 8.5 and 17.1 explain how); `Ok(())` is the
success value, with `()` meaning "nothing to return". This is convenient for small programs and
examples, though a till should still handle bad input itself rather than quit.

## Common mistakes

- **`?` in a function that returns nothing.** The compiler refuses: the function must return a
  `Result` or `Option` for `?` to return the error.
- **`unwrap` on input.** Users will type unexpected things; handle the `Err`.
- **Printing an error and carrying on as if all was fine.** Return the error, or handle it fully.
- **Forgetting `Ok(...)` at the end.** A function returning `Result` must return `Ok(value)` on
  success, not just `value`.

## Going further

- *The Rust Programming Language*, [Recoverable Errors with Result](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)
- *Standard library*, [`Result`](https://doc.rust-lang.org/std/result/enum.Result.html) and
  [the `?` operator](https://doc.rust-lang.org/std/result/index.html#the-question-mark-operator-)

## Recap

- `Result<T, E>` is `Ok(value)` or `Err(error)`; `match` handles both.
- `unwrap` and `expect` panic on `Err`; use them only where an error means a bug.
- Functions that can fail return a `Result` and let the caller decide.
- `?` returns the error early, in functions that return `Result` (or `Option` for `Option`).
- `main` can return `Result<(), Box<dyn Error>>`; an error then ends the program with exit code 1.

**You now know how to handle errors without crashing.** Next, lesson 6.3 puts Track 1 together in the
café till.
