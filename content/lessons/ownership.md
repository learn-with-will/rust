---
slug: ownership
title: "Ownership"
topic: ownership
kind: concept
summary: "Rust's three ownership rules: every value has one owner, a move hands it over, and the value is freed when its owner goes out of scope."
goal: "State the three ownership rules, explain a move and the borrow-of-moved-value error, and choose between a move, clone and a Copy type."
requires: [stack-and-heap, functions, variables-and-mutability]
api: ["String", "clone", "Copy"]
tags: [ownership, move, clone, copy, scope, drop]
related: [references-and-borrowing, borrow-checker-errors, drop-trait]
---
## Why you need it

> **Key idea:** every value in Rust has exactly **one** owner, and the owner decides when it is freed.

All day, the café's till creates text: "flat white", "latte with oat milk", a customer's name.
Each piece of text lives on the heap (lesson 3.1), and each must be freed exactly once when the
till no longer needs it. Free it too early and the till reads memory that holds something else.
Free it twice and memory gets corrupted. Never free it and the till slowly runs out of memory
during the lunch rush.

Many languages hand this job to a garbage collector that runs while the program runs. Rust
decides it **while compiling**, using a small set of rules called ownership. If your code breaks a
rule, it doesn't compile.

> **Ownership:** Rust's rules for which variable is responsible for a value, and so for freeing
> its memory. The compiler checks them; they cost nothing while the program runs.

## The ownership rules

> **Key idea:** three rules, and the compiler **checks** all of them.

1. Each value has an **owner**: the variable that holds it.
2. There is only **one owner** at a time.
3. When the owner goes **out of scope**, the value is dropped (its memory is freed).

A **scope** is the part of the program where a variable is valid: from the line that creates it to
the closing `}` of the block it was created in.

```rust
// src/main.rs
fn main() {
    {
        let note = String::from("extra hot");
        println!("Note: {note}");
    } // note goes out of scope: its text is freed here

    println!("{note}");
}
```

The last line doesn't compile:

```text
error[E0425]: cannot find value `note` in this scope
 --> src\main.rs:7:16
  |
7 |     println!("{note}");
  |                ^^^^
  |
help: the binding `note` is available in a different scope in the same function
```

Error messages in this course stop after the part the lesson explains. Your terminal shows a few
more lines, such as where `note` was created and a closing "For more information" line.

At the closing `}` Rust frees `note`'s text by calling a special function named `drop` for you.
You never free memory yourself, and you never forget to.

## Moves

> **Key idea:** assigning a `String` to another variable **moves** it; the old name stops working.

What happens when two variables could both own the same text?

```rust
// src/main.rs
fn main() {
    let order1 = String::from("flat white");
    let order2 = order1;

    println!("Order: {order2}");
    println!("Order: {order1}");
}
```

```text
error[E0382]: borrow of moved value: `order1`
 --> src\main.rs:6:23
  |
2 |     let order1 = String::from("flat white");
  |         ------ move occurs because `order1` has type `String`, which does not implement the `Copy` trait
3 |     let order2 = order1;
  |                  ------ value moved here
...
6 |     println!("Order: {order1}");
  |                       ^^^^^^ value borrowed here after move
```

The error tells the whole story. Step by step:

```sequence
@steps
actor o1: order1 | variable @neutral
actor o2: order2 | variable @primary
actor heap: Heap | "flat white" @amber
o1 -> heap: points to the text
= String::from puts the text on the heap. order1 holds a pointer to it, plus its length and capacity.
o1 --> o2: let order2 = order1
= Only the pointer, length and capacity are copied. The text on the heap is not.
note o1: no longer valid
= Two owners would free the same text twice, so Rust treats order1 as moved: using it is a compile error.
o2 -> heap: the only owner
= At the end of main, only order2 frees the text, exactly once.
```

> **You might think:** `let order2 = order1;` makes a second copy of the text, like in many other
> languages.
> **Actually:** nothing on the heap is copied. Ownership **moves** to `order2`, and `order1` can't
> be used again. Rust never makes a deep copy unless you ask for one.

## Clone and Copy

> **Key idea:** `clone` makes a real copy **on purpose**; small `Copy` values are copied automatically.

When the till really needs two separate strings, it asks for a copy with `clone`:

```rust
// src/main.rs
fn main() {
    let order1 = String::from("flat white");
    let order2 = order1.clone();

    println!("Order: {order1}");
    println!("Order: {order2}");

    let price1: u32 = 340;
    let price2 = price1;
    println!("Prices: {price1} and {price2}");
}
```

```text
Order: flat white
Order: flat white
Prices: 340 and 340
```

`clone` copies the text on the heap, so each variable owns its own. That takes time and memory,
which is why Rust makes you write it: a `.clone()` in the code is a visible sign of a copy.

The prices behave differently. `price1` is still usable after `let price2 = price1;`, with no
`clone`. A `u32` has a known, small size and lives entirely on the stack, so copying it is cheap,
and Rust copies it instead of moving it. Types that work this way have the **`Copy`** trait (a
*trait* is a named ability a type has; chapter 8 explains them). Among them:

- every integer type, such as `u32`, and every floating-point type, such as `f64`
- `bool` and `char`
- tuples made only of `Copy` types: `(u32, bool)` is `Copy`, `(u32, String)` is not

A `String` is not `Copy`, because it owns memory on the heap. That's what the error above meant by
"which does not implement the `Copy` trait".

## Ownership and functions

> **Key idea:** passing a value to a function **moves** it, just like an assignment.

```rust
// src/main.rs
fn print_ticket(order: String) {
    println!("Ticket: {order}");
}

fn main() {
    let order = String::from("latte");
    print_ticket(order);
    println!("Still have: {order}");
}
```

```text
error[E0382]: borrow of moved value: `order`
 --> src\main.rs:8:28
  |
6 |     let order = String::from("latte");
  |         ----- move occurs because `order` has type `String`, which does not implement the `Copy` trait
7 |     print_ticket(order);
  |                  ----- value moved here
8 |     println!("Still have: {order}");
  |                            ^^^^^ value borrowed here after move
  |
note: consider changing this parameter type in function `print_ticket` to borrow instead if owning the value isn't necessary
```

The parameter `order` became the owner, and the text was freed when `print_ticket` ended. A
function can hand ownership back by returning the value:

```rust
// src/main.rs
fn add_oat_milk(mut order: String) -> String {
    order.push_str(" with oat milk");
    order
}

fn main() {
    let order = String::from("latte");
    let order = add_oat_milk(order);
    println!("Order: {order}");
}
```

This prints `Order: latte with oat milk`. It works, but passing everything in and back out gets
tiring. The compiler's note above already hints at the better way, **borrowing**, which is the
next lesson.

## Common mistakes

- **Using a variable after moving it.** After `let b = a;` or `f(a)`, a `String` in `a` is gone.
  Use `b`, return the value, or borrow it (lesson 3.3).
- **Adding `.clone()` to silence every error.** It works, but each clone copies data. Ask first
  whether the code only needs to read the value; then a reference is enough.
- **Expecting a move for numbers.** `let b = a;` with a `u32` copies it, and both stay usable.
- **Using a variable after its block ends.** A value created inside `{ }` is dropped at the `}`.

## Going further

- *The Rust Programming Language*, [What Is Ownership?](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)
- *Compiler Error Index*, [E0382](https://doc.rust-lang.org/error_codes/E0382.html)
- *Standard library*, [the `Copy` trait](https://doc.rust-lang.org/std/marker/trait.Copy.html)

## Recap

- Each value has one owner; when the owner goes out of scope, the value is dropped.
- Assigning or passing a `String` moves it: the old variable can't be used again.
- `clone` makes a real copy of heap data, and you have to ask for it.
- `Copy` types (integers, floats, `bool`, `char`, tuples of them) are copied instead of moved.
- A function that takes ownership can give it back by returning the value.

**You now know who owns a value in Rust and when it is freed.** Next, lesson 3.3 lets the till use
a value without taking it over: references and borrowing.
