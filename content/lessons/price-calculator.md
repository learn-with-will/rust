---
slug: price-calculator
title: "Project: the price calculator"
topic: basics
kind: build
summary: "Put chapter 2 together: a program that prints the café's menu, reads an item and a quantity from the keyboard, and prints the price."
goal: "Combine arrays, functions, if, for and integer prices into a working program that reads numbers typed by the user."
requires: [control-flow, functions, scalar-types, tuples-and-arrays]
api: ["std::io::stdin", "read_line", "parse"]
tags: [project, input, menu, prices]
related: [cafe-till, result-and-question-mark, strings]
---
## What you'll build

> **Key idea:** a first real tool for the café: **ask**, **calculate**, **answer**.

A small program for the counter. It prints the menu with numbers, asks which item and how many,
and prints the price in euros:

```text
Corner Café menu
1. Espresso    250 cents
2. Latte       350 cents
3. Flat white  340 cents
4. Tea         220 cents
Item number:
2
How many?
3
3 x Latte: 10.50 euros
```

The `2` and the `3` are what the user typed. Everything else comes from the program. It uses only
this chapter: arrays for the menu, a `for` loop to print it, a function to ask for a number, `if`
to reject a wrong item number, and prices in whole cents. One new piece, reading from the
keyboard, is explained in step 3.

## Steps

**Step 1. A new project**

```bash
cargo new price-calculator
cd price-calculator
```

All the code goes into `src/main.rs`, replacing the "Hello, world!" program.

**Step 2. The menu**

The menu is two arrays of the same length: names and prices. Position 0 in one belongs to position
0 in the other.

```rust
// src/main.rs (part 1 of 2)
use std::io;

fn main() {
    let names = ["Espresso", "Latte", "Flat white", "Tea"];
    let prices = [250, 350, 340, 220];

    println!("Corner Café menu");
    for i in 0..names.len() {
        println!("{}. {:<10} {:>4} cents", i + 1, names[i], prices[i]);
    }

    let item = read_number("Item number:");
    if item == 0 || item > names.len() as u32 {
        println!("There is no item {item} on the menu.");
        return;
    }
    let quantity = read_number("How many?");

    let index = (item - 1) as usize;
    let total = prices[index] * quantity;
    let (euros, cents) = (total / 100, total % 100);
    println!("{quantity} x {}: {euros}.{cents:02} euros", names[index]);
}
```

What's new or worth a second look:

- **`use std::io;`** makes the standard library's input/output part available under the short name
  `io`. Lesson 7.2 explains `use`.
- **`for i in 0..names.len()`** counts from 0 up to 3, so the loop can print the number shown to the
  user (`i + 1`) next to the name and price at that position.
- **`{:<10}`** prints a value left-aligned in 10 characters, and **`{:>4}`** right-aligned in 4,
  so the prices line up in a column.
- **`item == 0 || item > names.len() as u32`**: `||` means "or". `names.len()` is a `usize`, so it is
  converted to `u32` with `as` to compare it with `item` (lesson 2.2).
- **`return;`** leaves `main` early, so nothing after it runs.
- **`(item - 1) as usize`** turns the user's number (1 to 4) into an index (0 to 3). Indexes are
  `usize`.
- **`let (euros, cents) = (...)`** destructures a tuple (lesson 2.3) to get both parts at once.

**Step 3. Reading a number**

Add this function below `main`:

```rust
// src/main.rs (part 2 of 2)
fn read_number(question: &str) -> u32 {
    println!("{question}");
    let mut line = String::new();
    io::stdin()
        .read_line(&mut line)
        .expect("Failed to read line");
    line.trim().parse().expect("Please type a whole number")
}
```

This is the one part that goes beyond chapter 2, so here it is line by line:

- **`let mut line = String::new();`** creates an empty piece of text that can grow. `String` is
  explained in lesson 3.1.
- **`io::stdin().read_line(&mut line)`** waits for the user to type a line and press Enter, then
  adds it to `line`. The `&mut` lets `read_line` change `line` without taking it over; lesson 3.3
  explains it. The calls are written on separate lines only to keep them readable.
- **`.expect("...")`**: reading can fail, and `expect` stops the program with this message if it
  does. Lesson 6.2 shows better ways to handle failures.
- **`line.trim()`** removes the Enter key's line break (and spaces) at both ends.
- **`.parse()`** turns the text into a number. Which kind of number? Rust works it out from the
  function's return type, `u32`. If the text isn't a whole number, `expect` stops the program with
  "Please type a whole number".
- The last line has no semicolon, so its value is what the function returns (lesson 2.4).

**Step 4. Run it**

```bash
cargo run
```

Type `2`, Enter, `3`, Enter, and you get the result shown at the top: 3 lattes, 10.50 euros.

## Check your work

Try the cases a real counter would meet:

- **An item that doesn't exist.** Type `9`. The program prints `There is no item 9 on the menu.`
  and ends. The `if` caught it before the array was used.
- **A word instead of a number.** Type `two`. The program stops:

```text
thread 'main' (18144) panicked at src\main.rs:31:25:
Please type a whole number: ParseIntError { kind: InvalidDigit }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

  This is a **panic** (lesson 6.1): your message from `expect`, followed by the error `parse` gave.
  The number after `main` identifies the thread and changes every run. A negative number such as
  `-1` gives the same panic, because a `u32` can't be negative.
- **A huge quantity.** Order item 3 and type `100000000`. 340 × 100,000,000 doesn't fit in a `u32`,
  so the debug build stops with `attempt to multiply with overflow` at line 20. This is the overflow
  check from lesson 2.2 in action.
- **Item 0.** Rejected by the `item == 0` part of the condition. Without it, `item - 1` would
  overflow, since a `u32` can't go below zero.

The program works, but two of these cases end in a crash, which is not how a till should behave.
Lesson 6.2 replaces `expect` with code that asks again, and lesson 6.3 rebuilds this calculator
into the full café till.

## Recap

- Two arrays of the same length can hold a simple menu: names and prices by position.
- `{:<10}` and `{:>4}` in `println!` line values up in columns.
- `io::stdin().read_line(&mut line)` reads a typed line; `trim()` and `parse()` turn it into a
  number, with the type taken from where the result goes.
- `expect` stops the program with a message when something fails; checks with `if` and `return`
  avoid some failures before they happen.
- Debug builds stop on integer overflow, even in a small program like this one.

**You now have a first working tool for the café's counter.** Next, chapter 3 explains the idea at
the heart of Rust: ownership, starting with the stack and the heap in lesson 3.1.
