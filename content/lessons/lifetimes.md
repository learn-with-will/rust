---
slug: lifetimes
title: "Lifetimes"
topic: lifetimes
kind: concept
summary: "How Rust makes sure a reference never outlives its data: what a lifetime is, why some function signatures need 'a, and what the annotation does and doesn't do."
goal: "Explain what a lifetime is, read the does-not-live-long-enough error, annotate a function returning a reference with 'a, and say what the annotation promises."
requires: [references-and-borrowing, slices, generics]
api: ["'a", "fn f<'a>(x: &'a str) -> &'a str"]
tags: [lifetimes, references, borrow-checker]
related: [lifetime-elision, lifetime-errors, references-and-borrowing]
---
## Why you need it

> **Key idea:** a **lifetime** is the stretch of code during which a reference is valid.

Lesson 3.3 promised that Rust never lets a reference point to freed memory. You've seen the
compiler enforce it: returning `&order` from a function that created `order` was refused. How does it
know? For each reference, it works out how long the reference is used and how long the data lives,
and checks that the data lives at least as long.

Usually that happens silently. But some function signatures leave the compiler unable to tell which
data a returned reference points to, and then you have to say it. That's what lifetime annotations
are for.

> **Lifetime:** the part of a program during which a reference may be used. Every reference has one,
> and the borrow checker makes sure it never extends past the life of the data.

## A reference that outlives its data

> **Key idea:** if the data is dropped while a reference to it is still **used**, the code doesn't
> compile.

```rust
// src/main.rs
fn main() {
    let receipt;
    {
        let order = String::from("latte");
        receipt = &order;
    }
    println!("{receipt}");
}
```

```text
error[E0597]: `order` does not live long enough
 --> src\main.rs:5:19
  |
4 |         let order = String::from("latte");
  |             ----- binding `order` declared here
5 |         receipt = &order;
  |                   ^^^^^^ borrowed value does not live long enough
6 |     }
  |     - `order` dropped here while still borrowed
7 |     println!("{receipt}");
  |                ------- borrow later used here
```

The message is a timeline: `order` is created on line 4, borrowed on line 5, dropped at the `}` on
line 6, and the borrow is still used on line 7. The reference would **dangle**. Move the `println!`
inside the block, or move `order` out of it, and the timeline works.

## When the compiler needs help

> **Key idea:** if a function returns a reference, the compiler must know **which input** it borrows
> from.

The receipt printer wants the longer of two drink names, to size its column:

```rust
// src/main.rs
fn longer_name(a: &str, b: &str) -> &str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    println!("{}", longer_name("latte", "flat white"));
}
```

```text
error[E0106]: missing lifetime specifier
 --> src\main.rs:1:37
  |
1 | fn longer_name(a: &str, b: &str) -> &str {
  |                   ----     ----     ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `a` or `b`
help: consider introducing a named lifetime parameter
  |
1 | fn longer_name<'a>(a: &'a str, b: &'a str) -> &'a str {
  |               ++++     ++          ++          ++
```

The help says it exactly. The result is `a` or `b`, depending on the values at run time. Every caller
has to know how long the result may be used, and the compiler checks each function on its own,
from its signature. So the signature must say how the output relates to the inputs.

## Lifetime annotations

> **Key idea:** `'a` **names** a lifetime, so a signature can say "these references are connected".

```rust
// src/main.rs
fn longer_name<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    let regular = String::from("latte");
    let special = String::from("flat white");
    let label = longer_name(&regular, &special);
    println!("Column width: {}", label.len());
}
```

```text
Column width: 10
```

Read the signature as: "for some lifetime `'a`, both inputs live at least as long as `'a`, and the
returned reference is valid for `'a` too". Lifetime names start with an apostrophe and are usually
short: `'a`, `'b`. Like a type parameter, `'a` is declared in angle brackets after the function name.

In practice, `'a` becomes the **shorter** of the two input lifetimes. So the result may only be used
while **both** inputs are alive:

```rust
// src/main.rs
fn longer_name<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    let regular = String::from("latte");
    let label;
    {
        let special = String::from("flat white");
        label = longer_name(&regular, &special);
    }
    println!("{label}");
}
```

```text
error[E0597]: `special` does not live long enough
  --> src\main.rs:10:39
   |
 9 |         let special = String::from("flat white");
   |             ------- binding `special` declared here
10 |         label = longer_name(&regular, &special);
   |                                       ^^^^^^^^ borrowed value does not live long enough
11 |     }
   |     - `special` dropped here while still borrowed
12 |     println!("{label}");
   |                ----- borrow later used here
```

You can see that `label` is "flat white", but the compiler only uses the signature: the result might
be either input, so it must not outlive either.

## What annotations don't do

> **Key idea:** annotations **describe** relationships; they never make anything live longer.

> **You might think:** writing `'a` tells Rust to keep a value alive for longer.
> **Actually:** lifetimes are only **checked**, never changed. An annotation says how references
> relate; the borrow checker then refuses any code that would break that promise.

Only annotate what is really connected. If a function returns a slice of its first parameter only, it
says so, and the second parameter needs no `'a`:

```rust
// src/main.rs
fn first_word<'a>(order: &'a str, note: &str) -> &'a str {
    println!("(note: {note})");
    match order.split_once(' ') {
        Some((word, _)) => word,
        None => order,
    }
}

fn main() {
    println!("{}", first_word("flat white", "extra hot"));
}
```

```text
(note: extra hot)
flat
```

## Common mistakes

- **Adding `'a` to every reference.** Annotate only what the output really borrows from.
- **Expecting `'a` to fix a value that's dropped too early.** Restructure the code so the data lives
  longer, or return an owned `String`.
- **Reading the error from the bottom.** E0597 is a timeline: declared, borrowed, dropped, used.
- **Forgetting to declare the lifetime.** `fn f(x: &'a str)` without `<'a>` after the name doesn't
  compile.

## Going further

- *The Rust Programming Language*, [Validating References with Lifetimes](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html)
- *Compiler Error Index*, [E0597](https://doc.rust-lang.org/error_codes/E0597.html) and
  [E0106](https://doc.rust-lang.org/error_codes/E0106.html)

## Recap

- A lifetime is how long a reference may be used; data must outlive every use of a reference to it.
- E0597 "does not live long enough" shows the timeline that breaks.
- A function returning a reference must say which inputs it borrows from: `fn f<'a>(x: &'a str) -> &'a str`.
- With one `'a` on several inputs, the result lives only as long as the shortest of them.
- Annotations describe and are checked; they never extend a value's life.

**You now know what lifetimes are and when to write them.** Next, lesson 9.2 shows why you usually
don't have to, and puts references inside structs.
