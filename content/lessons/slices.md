---
slug: slices
title: "Slices"
topic: ownership
kind: concept
summary: "A slice borrows part of a string or an array: &str and &[T], ranges counted in bytes, and why functions should take &str."
goal: "Take string and array slices with ranges, explain that string ranges count bytes, and write functions that accept &str and &[T]."
requires: [references-and-borrowing, tuples-and-arrays]
api: ["&str", "&[T]", "&s[a..b]"]
tags: [slices, str, arrays, ranges, utf-8]
related: [strings, vectors, lifetimes]
---
## Why you need it

> **Key idea:** a **slice** is a reference to **part** of a collection.

The till prints short labels on cups: just the first word of a drink, "Flat" for "Flat white".
The kitchen screen totals only the coffees, the first three prices of the menu. You could copy the
part you need into a new `String` or a new array, but that copies data for no reason, and the copy
doesn't stay connected to the original.

What you want is a reference, like in lesson 3.3, but to a **section** of the data instead of the
whole thing.

> **Slice:** a reference to a run of elements next to each other in a collection. It stores where
> the run starts and how long it is, and owns nothing.

## String slices

> **Key idea:** `&text[start..end]` borrows the text **from start up to, but not including, end**.

```rust
// src/main.rs
fn main() {
    let order = String::from("Flat white");
    let first = &order[0..4];
    let second = &order[5..];
    println!("{first} / {second}");
    let all = &order[..];
    println!("{all}");
}
```

```text
Flat / white
Flat white
```

The ranges are the ones from lesson 2.5:

- `[0..4]` starts at position 0 and stops before 4: "Flat".
- `[5..]` starts at 5 and runs to the end: "white".
- `[..4]` would start at the beginning; `[..]` is the whole text.

The type of a string slice is written **`&str`**. That's the type you met in lessons 2.3 and 3.1:
a **string literal** like `"Tea"` is a `&str` too, a slice pointing at text stored inside the
program file. That is why literals can't change: a slice only borrows.

## Positions are bytes

> **Key idea:** string positions count **bytes**, not letters, and a slice must not cut a letter
> in half.

Rust stores text as UTF-8, where letters like `a` take one byte but letters like `é` take two (more
in lesson 5.2). The café has plenty of those:

```rust
// src/main.rs
fn main() {
    let name = String::from("Café au lait");
    let first = &name[0..4];
    println!("{first}");
}
```

```text
thread 'main' (18720) panicked at src\main.rs:3:22:
end byte index 4 is not a char boundary; it is inside 'é' (bytes 3..5 of string)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

"Caf" takes bytes 0 to 2, and "é" takes bytes 3 and 4. Ending the slice at 4 would cut the `é` in
half, so the program stops instead of making broken text. `&name[0..5]` gives "Café". Lesson 5.2
shows safer ways to work with letters (`chars()`).

> **You might think:** `&name[0..4]` means "the first four letters".
> **Actually:** it means "the first four **bytes**". For plain English text that's the same; for
> "Café" it isn't.

## Functions that take &str

> **Key idea:** a parameter of type `&str` accepts **both** a `String` and a literal.

```rust
// src/main.rs
fn print_label(name: &str) {
    println!("[{name}]");
}

fn main() {
    let special = String::from("Flat white");
    print_label(&special);
    print_label(&special[0..4]);
    print_label("Tea");
}
```

```text
[Flat white]
[Flat]
[Tea]
```

`&special` is really a `&String`, but Rust turns it into a `&str` automatically where a `&str` is
expected (lesson 14.1 explains how). So a function that only reads text should take `&str`: it
then works with a whole `String`, part of one, or a literal. Lesson 3.3's `print_ticket(order:
&String)` would be better as `print_ticket(order: &str)`.

## Slices keep the borrow

> **Key idea:** a slice is a **borrow**, so the borrowing rules from lesson 3.3 apply to it.

```rust
// src/main.rs
fn main() {
    let mut order = String::from("Flat white");
    let drink = &order[0..4];
    order.clear();
    println!("{drink}");
}
```

```text
error[E0502]: cannot borrow `order` as mutable because it is also borrowed as immutable
 --> src\main.rs:4:5
  |
3 |     let drink = &order[0..4];
  |                  ----- immutable borrow occurs here
4 |     order.clear();
  |     ^^^^^^^^^^^^^ mutable borrow occurs here
5 |     println!("{drink}");
  |                ----- immutable borrow later used here
```

`clear()` empties the `String`, which needs a mutable borrow, while `drink` still points into the
text. If you had saved the numbers 0 and 4 instead of a slice, nothing would stop you from using
them after `clear()`, on text that no longer exists. A slice stays tied to its data, so the
compiler catches the mistake.

## Array slices

> **Key idea:** `&[T]` is a slice of **any** list of `T`: a whole array or part of one.

```rust
// src/main.rs
fn total(prices: &[u32]) -> u32 {
    let mut sum = 0;
    for price in prices {
        sum += price;
    }
    sum
}

fn main() {
    let prices = [250, 350, 340, 220];
    println!("All: {}", total(&prices));
    println!("Coffees: {}", total(&prices[0..3]));
}
```

```text
All: 1160
Coffees: 940
```

`&[u32]` reads "a slice of `u32` values". The function doesn't care how long the list is: an
array of four, the first three, or (in lesson 5.1) a vector. Taking `&[u32]` instead of
`[u32; 4]` makes it work for all of them.

| Owns the data | Borrows part of it |
|---|---|
| `String` | `&str` |
| `[u32; 4]` | `&[u32]` |

## Common mistakes

- **Counting letters instead of bytes.** Slicing through a multi-byte letter like `é` panics.
- **Taking `&String` or `&[u32; 4]` as a parameter.** `&str` and `&[u32]` accept more callers.
- **Changing a `String` while a slice of it is in use.** Finish with the slice first.
- **Expecting a slice to be a copy.** It's a view into the original; it owns nothing.

## Going further

- *The Rust Programming Language*, [The Slice Type](https://doc.rust-lang.org/book/ch04-03-slices.html)
- *Standard library*, [`str`](https://doc.rust-lang.org/std/primitive.str.html) and
  [slices](https://doc.rust-lang.org/std/primitive.slice.html)

## Recap

- A slice borrows a run of elements: `&text[0..4]` is a `&str`, `&prices[0..3]` a `&[u32]`.
- String literals are `&str` slices of text stored in the program.
- String ranges count bytes; cutting inside a letter panics.
- Functions that only read should take `&str` and `&[T]`.
- A slice is a borrow, so the owner can't be changed while the slice is in use.

**You now know how to borrow part of a value.** Next, lesson 3.5 practises reading the borrow
checker's errors, the ones you'll meet most.
