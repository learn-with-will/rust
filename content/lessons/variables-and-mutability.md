---
slug: variables-and-mutability
title: "Variables and mutability"
topic: basics
kind: concept
summary: "Variables with let are immutable unless you add mut; constants never change; shadowing makes a new variable with the same name."
goal: "Create variables with let and let mut, read the cannot-assign-twice error, declare a constant, and choose between shadowing and mut."
requires: [cargo-projects]
api: ["let", "let mut", "const"]
tags: [variables, mutability, constants, shadowing]
related: [scalar-types, functions, ownership]
---
## Why you need it

> **Key idea:** in Rust a value **can't change** unless you say it may.

The till keeps values while it works: how many cups are in the order, the name of the drink,
the most items one order may hold. Some of them change (a customer adds a cup); most never do once
they are set (the drink's name on this order line).

In many languages any line of code can change any variable. Then, when you read the code, it is
hard to know whether a value is still what it was. Rust turns this around: variables
are fixed by default, and you mark the ones that change.

> **Variable:** a name for a value, created with `let`. Rust calls this *binding* the value to the
> name.

## Immutable variables

> **Key idea:** `let` creates an **immutable** variable: set once, never changed.

```rust
// src/main.rs
fn main() {
    let quantity = 2;
    println!("Quantity: {quantity}");
    quantity = 3;
    println!("Quantity: {quantity}");
}
```

The compiler refuses this program:

```text
error[E0384]: cannot assign twice to immutable variable `quantity`
 --> src\main.rs:4:5
  |
2 |     let quantity = 2;
  |         -------- first assignment to `quantity`
3 |     println!("Quantity: {quantity}");
4 |     quantity = 3;
  |     ^^^^^^^^^^^^ cannot assign twice to immutable variable
  |
help: consider making this binding mutable
  |
2 |     let mut quantity = 2;
  |         +++
```

Read it as lesson 1.3 showed: the error code `E0384`, the line it found (4), the line that set the
value first (2), and a `help:` with the fix, including `+++` under the letters to add.

`{quantity}` inside the text of `println!` prints the variable's value. You can put any variable
name between the curly brackets.

> **Immutable:** can't be changed after it is set. **Mutable** is the opposite.

## Mutable variables

> **Key idea:** `let mut` makes a variable **mutable**, and tells every reader it will change.

```rust
// src/main.rs
fn main() {
    let mut quantity = 2;
    println!("Quantity: {quantity}");
    quantity = 3;
    println!("Quantity: {quantity}");
}
```

```text
Quantity: 2
Quantity: 3
```

The `mut` is a signal to anyone reading the code: look out, this value changes later. A variable
without `mut` is guaranteed to keep its value, which the compiler uses to catch mistakes like the
one above.

> **You might think:** immutable by default makes Rust awkward, since programs need to change
> things.
> **Actually:** you can make anything mutable with one word. The default only makes you **say**
> which values change, so that the compiler and other readers know.

## Constants

> **Key idea:** a `const` is a value fixed **for the whole program**, written in capitals.

```rust
// src/main.rs
const MAX_ITEMS_PER_ORDER: u32 = 20;

fn main() {
    println!("An order can hold up to {MAX_ITEMS_PER_ORDER} items.");
}
```

```text
An order can hold up to 20 items.
```

Constants differ from `let` variables in four ways:

- They use `const` instead of `let`, and can never be `mut`.
- You **must** write their type: here `u32`, a whole number (lesson 2.2 covers types).
- They can be declared outside any function, so every part of the program can use them.
- Their value must be known when compiling, not computed while the program runs.

By convention their names are in capitals with underscores. A name such as
`MAX_ITEMS_PER_ORDER` also explains a number that would otherwise appear in the code with no
explanation.

## Shadowing

> **Key idea:** a new `let` with the same name makes a **new** variable that hides the old one.

The receipt needs to line up names in columns, so the till needs a drink name's length:

```rust
// src/main.rs
fn main() {
    let name = "Flat white";
    let name = name.len();
    println!("Characters to print: {name}");

    {
        let name = name * 2;
        println!("Inside the block: {name}");
    }
    println!("After the block: {name}");
}
```

```text
Characters to print: 10
Inside the block: 20
After the block: 10
```

The second `let name` creates a new variable. It uses the old one's value (`.len()` gives the
length of the text), then **shadows** it: from that line on, `name` means the new variable. Inside
the `{ }` block a third `name` shadows the second, but only until the block ends; after the `}` the
second one is back.

Shadowing is not the same as `mut`. With shadowing, the new variable can even have a **different
type**: the first `name` was text, the second is a number. With `mut` that is not allowed:

```rust
// src/main.rs
fn main() {
    let mut label = "Latte";
    label = label.len();
    println!("{label}");
}
```

```text
error[E0308]: mismatched types
 --> src\main.rs:3:13
  |
2 |     let mut label = "Latte";
  |                     ------- expected due to this value
3 |     label = label.len();
  |             ^^^^^^^^^^^ expected `&str`, found `usize`
```

A mutable variable keeps its type; only its value changes. `&str` is the type of a piece of text
and `usize` a kind of whole number; lessons 2.2 and 3.4 explain both.

| You want to | Use |
|---|---|
| change a value later | `let mut` |
| turn a value into a new one, maybe of another type | shadowing (`let` again) |
| a fixed value for the whole program | `const` |

## Common mistakes

- **Forgetting `mut`.** The error `cannot assign twice to immutable variable` and its help line tell
  you exactly where to add it.
- **Adding `mut` everywhere just in case.** The compiler warns about a `mut` that is never used, and
  you lose the guarantee that the value stays put.
- **Expecting shadowing inside a block to last.** A `let` inside `{ }` ends at the `}`.
- **Leaving out a constant's type.** `const MAX = 20;` doesn't compile; write `const MAX: u32 = 20;`.

## Going further

- *The Rust Programming Language*, [Variables and Mutability](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html)
- *Compiler Error Index*, [E0384](https://doc.rust-lang.org/error_codes/E0384.html)

## Recap

- `let` creates an immutable variable; changing it is error E0384.
- `let mut` allows changes and tells readers the value will change.
- `const` values are fixed for the whole program, need a type and are written in capitals.
- Shadowing with a new `let` makes a new variable, which may have a different type; `mut` can't
  change the type.

**You now know how Rust variables work and when they may change.** Next, lesson 2.2 looks at what
goes inside them: numbers, booleans and characters.
