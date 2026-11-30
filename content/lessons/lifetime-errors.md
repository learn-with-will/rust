---
slug: lifetime-errors
title: "Lifetime errors"
topic: lifetimes
kind: troubleshoot
summary: "Fix the lifetime errors you'll meet most: borrowed values that don't live long enough, temporaries dropped while borrowed, missing lifetime specifiers."
goal: "Recognise errors E0597, E0716 and E0106, explain which value is dropped too early, and fix each by keeping the value alive or owning the data."
requires: [lifetimes, lifetime-elision, vectors]
api: ["E0597", "E0716", "E0106"]
tags: [lifetimes, errors, debugging, borrow-checker]
related: [borrow-checker-errors, lifetimes, lifetime-elision]
---
## What you see

> **Key idea:** every lifetime error says **which value is dropped** while a reference to it is still
> needed.

The till's code has started storing references: a list of table names, a trimmed label, a helper
that picks one of two notes. Each produces a lifetime error. Here are the three you'll meet most.

### E0597 in a loop

```rust
// src/main.rs
fn main() {
    let mut names: Vec<&str> = Vec::new();
    for n in 1..=2 {
        let name = format!("Table {n}");
        names.push(&name);
    }
    println!("{names:?}");
}
```

```text
error[E0597]: `name` does not live long enough
 --> src\main.rs:5:20
  |
2 |     let mut names: Vec<&str> = Vec::new();
  |         --------- variable `names` declared here
3 |     for n in 1..=2 {
4 |         let name = format!("Table {n}");
  |             ---- binding `name` declared here
5 |         names.push(&name);
  |                    ^^^^^ borrowed value does not live long enough
6 |     }
  |     - `name` dropped here while still borrowed
7 |     println!("{names:?}");
  |                ----- borrow later used here
  |
  = note: `names` is a collection that stores borrowed references, but `name` does not live long enough to be stored in it
```

### E0716: a temporary value

```rust
// src/main.rs
fn main() {
    let label = String::from("  Latte ").trim();
    println!("[{label}]");
}
```

```text
error[E0716]: temporary value dropped while borrowed
 --> src\main.rs:2:17
  |
2 |     let label = String::from("  Latte ").trim();
  |                 ^^^^^^^^^^^^^^^^^^^^^^^^       - temporary value is freed at the end of this statement
  |                 |
  |                 creates a temporary value which is freed while still in use
3 |     println!("[{label}]");
  |                 ----- borrow later used here
```

### E0106: a missing lifetime specifier

```rust
// src/main.rs
fn pick_note(kitchen: &str, counter: &str, for_kitchen: bool) -> &str {
    if for_kitchen { kitchen } else { counter }
}

fn main() {
    println!("{}", pick_note("extra hot", "to go", true));
}
```

```text
error[E0106]: missing lifetime specifier
 --> src\main.rs:1:66
  |
1 | fn pick_note(kitchen: &str, counter: &str, for_kitchen: bool) -> &str {
  |                       ----           ----                        ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `kitchen` or `counter`
```

## Why it happens

> **Key idea:** a reference may only be used while its data is alive, and the compiler checks
> **function by function**.

### The loop

`name` is created inside the loop body and dropped at the end of each round. The vector, declared
outside the loop, keeps a reference to it for the `println!` after the loop: the note in the message
says exactly that. The data dies at line 6; the reference is used at line 7.

### The temporary

`String::from("  Latte ")` creates a `String` that isn't stored in any variable: a **temporary**.
`.trim()` returns a `&str` slice into it. Temporaries are dropped at the end of the statement, the
`;` on line 2, so `label` would point into freed text on line 3.

### The missing specifier

The function returns one of two references, decided at run time. Lifetime elision (lesson 9.2) can't
decide which input the output borrows from, and the compiler checks each function from its signature
alone, so it needs to be told.

## How to fix it

> **Key idea:** either **keep the data alive** as long as the reference, or **own** the data instead.

### The loop: store owned values

The vector only borrowed the names because its type said `Vec<&str>`. Make it own them:

```rust
// src/main.rs
fn main() {
    let mut names: Vec<String> = Vec::new();
    for n in 1..=2 {
        let name = format!("Table {n}");
        names.push(name);
    }
    println!("{names:?}");
}
```

```text
["Table 1", "Table 2"]
```

`names.push(name)` moves each `String` into the vector, which keeps it alive as long as it needs.
This is the most common fix for lifetime trouble: **own, don't borrow**.

### The temporary: give it a name, or own the result

```rust
// src/main.rs
fn main() {
    let typed = String::from("  Latte ");
    let label = typed.trim();
    let owned_label = String::from("  Mocha ").trim().to_string();
    println!("[{label}] [{owned_label}]");
}
```

```text
[Latte] [Mocha]
```

Either bind the `String` to a variable first (as the compiler's help suggests), so it lives to the end
of the block, or turn the slice into an owned `String` with `.to_string()` before the temporary is
dropped.

### The missing specifier: annotate, or return owned

If the returned reference really comes from either input, say so with one lifetime (lesson 9.1):

```rust
// src/main.rs
fn pick_note<'a>(kitchen: &'a str, counter: &'a str, for_kitchen: bool) -> &'a str {
    if for_kitchen { kitchen } else { counter }
}

fn main() {
    println!("{}", pick_note("extra hot", "to go", true));
}
```

```text
extra hot
```

Returning a `String` instead (`-> String` with `.to_string()`) also works, and frees the caller from
keeping both inputs alive.

| Error | Usual fix |
|---|---|
| E0597 does not live long enough | own the data, or move the value to an outer scope |
| E0716 temporary dropped while borrowed | bind it with `let`, or `.to_string()` |
| E0106 missing lifetime specifier | annotate with `'a`, or return an owned value |

## Recap

- E0597 names a value dropped while still borrowed; read its timeline from top to bottom.
- E0716 means a temporary died at the end of a statement; give it a name or own the result.
- E0106 means the signature must say which input an output reference borrows from.
- The most common fix is to own the data (`String`, `Vec<String>`) instead of borrowing it.
- `'static` is rarely the right fix, even when the compiler mentions it.

**You've finished chapter 9: you can read and fix lifetime errors.** Next, chapter 10 treats functions
as values: closures, in lesson 10.1.
