---
slug: lifetime-elision
title: "Lifetime elision and 'static"
topic: lifetimes
kind: concept
summary: "Why most signatures need no lifetimes (the three elision rules), how a struct holds a reference with <'a>, and what 'static really means."
goal: "Apply the three elision rules, define a struct that holds a reference, and explain &'static str and the T: 'static bound."
requires: [lifetimes, structs, trait-bounds]
api: ["struct S<'a>", "&'static str", "T: 'static"]
tags: [lifetimes, elision, static, structs]
related: [lifetimes, lifetime-errors, threads]
---
## Why you need it

> **Key idea:** most of the time the compiler **fills in** lifetimes by itself, following three rules.

Since lesson 3.4 you've written functions like `fn print_label(name: &str)` and methods taking
`&self` that return `&str`, all without a single `'a`. Lesson 9.1's `longer_name` was different:
it had two reference parameters and returned one. This lesson explains the rules that decide when you
must write lifetimes, then uses them where they can't be avoided: structs that hold references.

## The elision rules

> **Key idea:** three fixed rules; if they **settle** every output lifetime, you write nothing.

Leaving out lifetimes the compiler can infer is called **lifetime elision**. The compiler applies
these rules to a function's signature:

1. Every reference **parameter** gets its own lifetime.
2. If there is **exactly one** input lifetime, every output reference gets it.
3. If one of the parameters is **`&self` or `&mut self`**, every output reference gets `self`'s
   lifetime.

If an output reference is still unsettled after the three rules, you get error E0106 and must
annotate.

| Signature | Result |
|---|---|
| `fn trim_label(label: &str) -> &str` | rule 2: output borrows from `label` |
| `fn longer_name(a: &str, b: &str) -> &str` | two inputs, no `self`: annotate |
| `fn first_word(&self, sep: char) -> &str` | rule 3: output borrows from `self` |

The rules aren't guesses: they cover the patterns that come up over and over, and they only fill in
what the code would mean anyway.

## Structs that hold references

> **Key idea:** a struct field that is a reference needs a **lifetime parameter** on the struct.

A kitchen ticket can borrow the note from the order instead of copying it. But try it without a
lifetime:

```rust
// src/main.rs
struct OrderNote {
    text: &str,
}

fn main() {}
```

```text
error[E0106]: missing lifetime specifier
 --> src\main.rs:2:11
  |
2 |     text: &str,
  |           ^ expected named lifetime parameter
  |
help: consider introducing a named lifetime parameter
  |
1 ~ struct OrderNote<'a> {
2 ~     text: &'a str,
  |
```

A struct's definition has no inputs to take a lifetime from, so you always declare one:

```rust
// src/main.rs
struct OrderNote<'a> {
    text: &'a str,
}

impl<'a> OrderNote<'a> {
    fn first_word(&self) -> &str {
        match self.text.split_once(' ') {
            Some((word, _)) => word,
            None => self.text,
        }
    }
}

fn main() {
    let order = String::from("extra hot, oat milk");
    let note = OrderNote { text: &order };
    println!("Kitchen sees: {}", note.first_word());
}
```

```text
Kitchen sees: extra
```

`OrderNote<'a>` means "an `OrderNote` can't outlive the text it borrows". The borrow checker then makes
sure `order` stays alive as long as `note` is used. `impl<'a> OrderNote<'a>` declares the lifetime for
the methods, like `impl<T>` in lesson 8.1. And `first_word` needs no annotation, thanks to rule 3.

Most structs **own** their data (`String`, not `&str`), as lesson 4.1 recommended, and need no
lifetimes at all. Borrowing structs are for short-lived views of data that lives elsewhere.

## The 'static lifetime

> **Key idea:** **`'static`** means "valid for the whole run of the program".

There's one lifetime with a built-in name. String literals have it:

```rust
// src/main.rs
fn welcome() -> &'static str {
    "Welcome to Corner Café!"
}

fn main() {
    println!("{}", welcome());
}
```

```text
Welcome to Corner Café!
```

The text of a literal is stored in the program file, so a reference to it is valid as long as the
program runs. That's why `welcome` can return a reference without any input to borrow from.

`'static` also appears as a **bound**, `T: 'static`, for example on threads (lesson 15.1). It means
something different:

```rust
// src/main.rs
fn store<T: std::fmt::Debug + 'static>(value: T) {
    println!("stored {value:?}");
}

fn main() {
    store(String::from("latte"));
    store("tea");
    let local = String::from("mocha");
    store(&local);
}
```

```text
error[E0597]: `local` does not live long enough
  --> src\main.rs:9:11
   |
 8 |     let local = String::from("mocha");
   |         ----- binding `local` declared here
 9 |     store(&local);
   |     ------^^^^^^-
   |     |     |
   |     |     borrowed value does not live long enough
   |     argument requires that `local` is borrowed for `'static`
10 | }
   | - `local` dropped here while still borrowed
```

An owned `String` **satisfies** `T: 'static`, although it will be dropped like any other value. A
literal does too. Only the borrowed `&local` fails: a reference to a local variable can't be valid
for the whole program. So `T: 'static` means "`T` holds no borrowed references that could stop being
valid", not "the value lives forever".

> **You might think:** `'static` means the value lives until the program ends.
> **Actually:** `&'static` is a reference that is valid until the end; a `T: 'static` bound only means
> the type contains no short-lived borrows. Owned values like `String` meet it and are still dropped
> normally.

## Common mistakes

- **Adding `'static` because the compiler suggested it.** It's usually the wrong fix; often the
  answer is to own the data (lesson 9.3).
- **References in structs by default.** Own the data (`String`) unless you need a short-lived view.
- **Forgetting `impl<'a>`.** A struct with a lifetime needs it declared on its `impl` too.
- **Annotating signatures the rules already cover.** `fn f(x: &str) -> &str` needs no `'a`.

## Going further

- *The Rust Programming Language*, [Lifetime Elision](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html#lifetime-elision)
  and [The Static Lifetime](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html#the-static-lifetime)
- *The Rust Reference*, [Lifetime elision](https://doc.rust-lang.org/reference/lifetime-elision.html)
- *Rust by Example*, [Static](https://doc.rust-lang.org/rust-by-example/scope/lifetime/static_lifetime.html)

## Recap

- Elision rules: each reference parameter gets a lifetime; one input lifetime goes to the outputs;
  `&self`'s lifetime goes to the outputs.
- When the rules leave an output unsettled, annotate (E0106).
- A struct holding a reference needs a lifetime parameter: `struct OrderNote<'a> { text: &'a str }`.
- `&'static str` is valid for the whole program; string literals have it.
- `T: 'static` means "no short-lived borrows inside"; owned values like `String` meet it.

**You now know when lifetimes are written for you and when you write them.** Next, lesson 9.3 fixes
the lifetime errors you'll meet most.
