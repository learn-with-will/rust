---
slug: strings
title: "Strings"
topic: collections
kind: concept
summary: "Build and change text with String: push_str, +, format!; why Rust strings are UTF-8 bytes, why s[0] doesn't compile, and how chars() and bytes() help."
goal: "Choose between String and &str, build text with push_str, + and format!, and explain UTF-8 lengths, the no-indexing rule and chars()."
requires: [slices, vectors]
api: ["String", "format!", ".chars()"]
tags: [strings, utf-8, text, format]
related: [slices, hash-maps, standard-traits]
---
## Why you need it

> **Key idea:** a Rust string is **UTF-8 text**, and that explains every rule in this lesson.

The till prints a lot of text: receipt lines, cup labels, the café's name. The café is called
"Corner Café", and its menu has "Café au lait". Lesson 3.4 already showed that slicing "Café" at the
wrong place crashes. This lesson explains how Rust stores text, so those rules stop being
surprises.

There are two string types you use all the time:

| Type | What it is |
|---|---|
| `String` | owned text on the heap that can grow and change |
| `&str` | a borrowed view of text: a slice or a literal |

Functions that only read text take `&str`; values that keep text, like a struct field, own a
`String` (lessons 3.4 and 4.1).

## Building text

> **Key idea:** `push_str` and `push` **add** to a `String`; `+` and `format!` **combine** strings.

```rust
// src/main.rs
fn main() {
    let mut receipt = String::new();
    receipt.push_str("Latte");
    receipt.push(' ');
    receipt.push_str("x2");

    let header = String::from("Corner Café: ");
    let line = header + &receipt;
    println!("{line}");

    let total = format!("{receipt} = {} cents", 2 * 350);
    println!("{total}");
}
```

```text
Corner Café: Latte x2
Latte x2 = 700 cents
```

- `push_str` adds a `&str`; `push` adds one `char`.
- `header + &receipt` joins two strings, but look closely: the left side is a `String` that is
  **moved**, and the right side is borrowed. The result reuses `header`'s memory. After this line,
  `header` can't be used any more (it's the "borrow of moved value" error from lesson 3.2 if you
  try).
- `format!` (lesson 4.2) builds a new `String` and takes everything by reference, so nothing is
  moved. For more than two pieces it's much easier to read than a chain of `+`.

## UTF-8: bytes, not letters

> **Key idea:** a `String` is a list of **bytes** in UTF-8, and one letter can take **several**
> bytes.

> **UTF-8:** the standard way to store Unicode text as bytes. Plain English letters take 1 byte;
> letters like é take 2; most Chinese characters 3; many emoji 4.

```rust
// src/main.rs
fn main() {
    let name = String::from("Café");
    println!("{} bytes, {} chars", name.len(), name.chars().count());
    for b in name.bytes() {
        print!("{b} ");
    }
    println!();
    for c in name.chars() {
        print!("[{c}] ");
    }
    println!();
}
```

```text
5 bytes, 4 chars
67 97 102 195 169 
[C] [a] [f] [é] 
```

`len()` counts **bytes**: 5, because the `é` is stored as the two bytes 195 and 169. `chars()` goes
through the text one `char` (lesson 2.2) at a time, and `count()` counts them. `print!` is
`println!` without the line break.

> **You might think:** `"Café".len()` is 4, the number of letters.
> **Actually:** it's **5**: `len()` counts bytes. Use `chars().count()` to count characters.

Even `chars()` isn't always "letters as a person sees them". The same "é" can also be written as a
plain `e` followed by a separate accent character:

```rust
// src/main.rs
fn main() {
    let name = "Cafe\u{301}";
    println!("{name}: {} chars", name.chars().count());
}
```

```text
Café: 5 chars
```

It prints as "Café", yet it's five `char`s. Splitting text into letters exactly as people read them
needs a library from crates.io (lesson 7.4); the standard library doesn't do it.

## No indexing with a number

> **Key idea:** `name[0]` **doesn't compile**, because "the character at position 0" has no single
> meaning in UTF-8.

```rust
// src/main.rs
fn main() {
    let name = String::from("Café");
    let first = name[0];
    println!("{first}");
}
```

```text
error[E0277]: the type `str` cannot be indexed by `{integer}`
 --> src\main.rs:3:22
  |
3 |     let first = name[0];
  |                      ^ string indices are ranges of `usize`
  |
  = help: the trait `SliceIndex<str>` is not implemented for `{integer}`
  = note: you can use `.chars().nth()` or `.bytes().nth()`
```

Should `name[0]` be the byte `67`, or the `char` `'C'`? For `name[3]`, half an `é` isn't a
character at all. Rather than guess, Rust refuses, and the note points to the two clear options:
`.chars().nth(0)` for the first `char` (it returns an `Option`, since the text may be shorter),
`.bytes().nth(0)` for the first byte. Ranges like `&name[0..3]` do work, with the rule from lesson
3.4: they count bytes and must not cut a character.

## Useful String methods

```rust
// src/main.rs
fn main() {
    let typed = "  flat white ";
    let clean = typed.trim();
    println!("[{clean}]");
    println!("{}", clean.to_uppercase());
    println!("{}", clean.contains("white"));
    println!("{}", clean.replace("white", "black"));
}
```

```text
[flat white]
FLAT WHITE
true
flat black
```

`trim`, `contains` and `replace` work on any `&str`; `to_uppercase` and `replace` return a new
`String`. The standard library's documentation for `str` lists dozens more.

## Common mistakes

- **Using `len()` as a count of letters.** It counts bytes; use `chars().count()`.
- **Indexing with `s[0]`.** Use `chars().nth(0)`, or a byte range that ends on a character
  boundary.
- **Using a `String` after `+` moved it.** Put it on the right of `+` (as `&s`), or use `format!`.
- **Storing `&str` in a struct to avoid a copy.** Own the text as `String` unless you've learned
  lifetimes (chapter 9).

## Going further

- *The Rust Programming Language*, [Storing UTF-8 Encoded Text with Strings](https://doc.rust-lang.org/book/ch08-02-strings.html)
- *Standard library*, [`String`](https://doc.rust-lang.org/std/string/struct.String.html) and
  [`str`](https://doc.rust-lang.org/std/primitive.str.html)

## Recap

- `String` owns growable text; `&str` borrows text. Take `&str`, store `String`.
- `push_str`, `push`, `+` (moves the left side) and `format!` (moves nothing) build text.
- Strings are UTF-8 bytes: `len()` counts bytes, `chars()` goes through characters.
- `s[0]` doesn't compile; use `chars().nth(0)` or byte ranges on character boundaries.
- Even `chars()` isn't always what a reader sees as one letter.

**You now know how Rust handles text and why.** Next, lesson 5.3 stores values by name instead of
by position: hash maps.
