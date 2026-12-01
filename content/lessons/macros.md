---
slug: macros
title: "Macros"
topic: advanced-features
kind: concept
summary: "Code that writes code: how macros differ from functions, a macro_rules! macro for the café menu, and the three kinds of procedural macro you already use."
goal: "Explain how a macro differs from a function, write a macro_rules! macro with repetition, read its errors, and name the three kinds of procedural macro."
requires: [functions, vectors, standard-traits]
api: ["macro_rules!", "$($x:expr)*", "#[derive(...)]"]
tags: [macros, metaprogramming, macro-rules, procedural-macros]
related: [cargo-projects, standard-traits, serde]
---
## Why you need it

> **Key idea:** a **macro** runs **while compiling** and produces Rust code, which is then compiled.

Since lesson 1.3 you've typed `!` after `println!`, `vec!`, `format!` and `panic!`, and put
`#[derive(Debug)]` above structs. They're macros, and they can do things no function can:
`println!("{name}")` checks the format string against its arguments while compiling, and takes any
number of arguments. `#[derive]` writes whole `impl` blocks. This lesson shows how they work and how to
write a simple one.

> **Macro:** a way of writing code that writes other code (**metaprogramming**). A macro call is
> expanded into ordinary Rust code before the compiler checks and compiles it.

## Macros vs. functions

| | Function | Macro |
|---|---|---|
| runs | while the program runs | while compiling |
| arguments | a fixed number, with types | any number, any tokens |
| can generate | a value | code: items, `impl`s, expressions |

The cost: macros are harder to read, write and debug than functions. Use a function when one will do.

## macro_rules!

> **Key idea:** `macro_rules!` defines a macro by **patterns over code**: if the call matches a pattern,
> it's replaced by that pattern's template.

The café wants to write menus as `"latte" => 350` lines:

```rust
// src/main.rs
macro_rules! menu {
    () => {
        Vec::new()
    };
    ($($name:expr => $price:expr),+ $(,)?) => {{
        let mut items = Vec::new();
        $(items.push(($name, $price));)*
        items
    }};
}

fn main() {
    let today = menu! {
        "espresso" => 250,
        "latte" => 350,
    };
    println!("{today:?}");
    let empty: Vec<(&str, u32)> = menu!();
    println!("{} items tomorrow", empty.len());
}
```

```text
[("espresso", 250), ("latte", 350)]
0 items tomorrow
```

A macro has one or more **rules**, tried from top to bottom. The first, `()`, handles an empty call.
Reading the second rule's pattern, on the left of `=>`:

- `$name:expr` captures one **expression** and names it `$name`. Other **fragment types** include
  `ident` (a name), `ty` (a type) and `tt` (any single token tree).
- `$( ... ),+` means "repeat this part, separated by commas, one or more times" (`*` would mean zero or
  more).
- `$(,)?` allows an optional trailing comma.

On the right, `$( items.push(($name, $price)); )*` repeats once for each captured pair. Why a separate
rule for `menu!()`? With `*` and no items, the expansion would be `let mut items = Vec::new(); items`,
and the compiler warns that `items` doesn't need `mut`: warnings apply to the expanded code. The double
braces `{{ ... }}` make the expansion a block expression, so the macro can be used as a value. A macro can
be called with `()`, `[]` or `{}`; `menu!{ ... }` reads well for a list.

## When the call doesn't match

```rust
// src/main.rs (continued)
fn broken() {
    let bad = menu!("tea" 220);
}
```

```text
error: no rules expected `220`
  --> src\main.rs:23:27
   |
 1 | macro_rules! menu {
   | ----------------- when calling this macro
...
23 |     let bad = menu!("tea" 220);
   |                           ^^^ no rules expected this token in macro call
```

No rule fits: the second rule's pattern expected `=>` after the name. Macro errors point at the call **and** the macro
definition, which helps, but complex macros quickly become hard to follow. The standard library's
`vec!` is written with `macro_rules!` in much the same way as `menu!`.

## Procedural macros

> **Key idea:** **procedural macros** are Rust functions that take code as input and return new code.

`macro_rules!` matches patterns. Procedural macros are full programs, compiled before your crate, that
receive the code as a stream of tokens and return new tokens. They come in three kinds, and you've used
each:

- **Derive macros** are written `#[derive(Name)]` on a struct or enum: `#[derive(Debug)]`, or Serde's
  `Serialize` (lesson 19.1).
- **Attribute macros** are written `#[name]` on an item: `#[tokio::main]` (lesson 16.1).
- **Function-like macros** are called like `name!(...)`, as in crates that parse their own syntax.

Writing one needs a separate crate of the special `proc-macro` type and usually the `syn` and `quote`
crates; the Rust Book's chapter 20.5 walks through a derive macro. For most programs, using them is
what matters: `#[derive(Serialize)]` writes the serialization code you'd otherwise write by hand.

## Common mistakes

- **Writing a macro where a function works.** Functions are easier to read, test and debug.
- **Forgetting the `!` when calling.** `menu(...)` looks for a function named `menu`.
- **Defining a `macro_rules!` macro below its first use.** In a file, a macro is only usable after its
  definition.
- **Expecting a macro's fragments to be type-checked in the pattern.** Matching is on syntax; type errors
  appear only in the expanded code.

## Going further

- *The Rust Programming Language*, [Macros](https://doc.rust-lang.org/book/ch20-05-macros.html)
- *The Rust Reference*, [Macros by example](https://doc.rust-lang.org/reference/macros-by-example.html)
  and [Procedural macros](https://doc.rust-lang.org/reference/procedural-macros.html)

## Recap

- Macros run while compiling and expand into Rust code; their names end in `!` when called.
- `macro_rules!` matches calls against patterns with fragments like `$x:expr` and repetitions `$(...),*`.
- Macro errors point at both the call and the definition.
- Procedural macros come as derive, attribute and function-like macros, defined in `proc-macro` crates.

**You now know what macros are and how to write a simple one.** Next, lesson 18.4 looks at the part of
Rust where the compiler trusts you: unsafe code.
