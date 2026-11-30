---
slug: references-and-borrowing
title: "References and borrowing"
topic: ownership
kind: concept
summary: "Use a value without taking ownership: shared references to read, mutable references to change, and the rule of many readers or one writer."
goal: "Pass values by reference with & and &mut, state the borrowing rules, and explain how they prevent changes while someone reads and dangling references."
requires: [ownership]
api: ["&", "&mut"]
tags: [references, borrowing, mutable-references, borrow-checker]
related: [slices, borrow-checker-errors, lifetimes]
---
## Why you need it

> **Key idea:** a **reference** lets code use a value while someone else keeps owning it.

In lesson 3.2, printing a ticket took the order away: `print_ticket(order)` moved the `String` into
the function, and the order was gone afterwards. Handing it back with a return value works, but
imagine doing that for every function that only wants to *look* at the order.

At the café, the barista doesn't take the order slip home; they read it and give it back. Rust
has the same idea: you can **lend** a value.

> **Reference:** a value that points to another value without owning it, written with `&`.
> Creating one is called **borrowing**.

## Shared references

> **Key idea:** `&value` lends a value for **reading**; the owner keeps it.

```rust
// src/main.rs
fn print_ticket(order: &String) {
    println!("Ticket: {order}");
}

fn main() {
    let order = String::from("latte");
    print_ticket(&order);
    println!("Still have: {order}");
}
```

```text
Ticket: latte
Still have: latte
```

Two `&` make the difference: the parameter's type is `&String` (a reference to a `String`), and
the call passes `&order` (a reference to `order`). The function gets a pointer to the `String`; when
it ends, the reference disappears, but nothing is freed, because the reference never owned the
text. `main` still owns `order` and can keep using it.

Through a plain `&` reference you can only read. Trying to change the value is a compile error.

## Mutable references

> **Key idea:** `&mut value` lends a value for **changing**, and the owner must be `mut` too.

```rust
// src/main.rs
fn add_oat_milk(order: &mut String) {
    order.push_str(" with oat milk");
}

fn main() {
    let mut order = String::from("latte");
    add_oat_milk(&mut order);
    println!("Order: {order}");
}
```

```text
Order: latte with oat milk
```

Three places say `mut`: the variable (`let mut order`), the reference passed in (`&mut order`)
and the parameter's type (`&mut String`). Each is a deliberate signal: this code changes the
order. Compare it with lesson 3.2's version, which had to take the `String` and return it: here
`main` never lets go.

## The borrowing rules

> **Key idea:** at any moment, a value has **either** any number of readers **or** exactly one
> writer.

1. You can have **many shared references** (`&`) to a value at the same time,
2. **or one mutable reference** (`&mut`), but not both at once.
3. A reference must always point to a valid value.

Why so strict? Picture the till: the receipt printer is reading the order while the barista's
screen changes it. The receipt may print half old, half new text. Worse, adding text can move the
`String` to a bigger block on the heap (lesson 3.1), and the printer would be reading memory that
was just freed. Rust's rules make that situation impossible to compile:

```rust
// src/main.rs
fn main() {
    let mut order = String::from("latte");
    let receipt = &order;
    let till = &mut order;
    till.push_str(" with oat milk");
    println!("Receipt: {receipt}");
}
```

```text
error[E0502]: cannot borrow `order` as mutable because it is also borrowed as immutable
 --> src\main.rs:4:16
  |
3 |     let receipt = &order;
  |                   ------ immutable borrow occurs here
4 |     let till = &mut order;
  |                ^^^^^^^^^^ mutable borrow occurs here
5 |     till.push_str(" with oat milk");
6 |     println!("Receipt: {receipt}");
  |                         ------- immutable borrow later used here
```

The error shows all three parts: where the reading borrow starts (line 3), where the writing
borrow starts (line 4), and where the reading borrow is still used (line 6). Two writers at once
are refused too, with error E0499 ("cannot borrow `order` as mutable more than once at a time").

The part of the compiler that checks these rules is called the **borrow checker**.

## How long a borrow lasts

> **Key idea:** a borrow lasts until the reference is **last used**, not until the end of the
> block.

Move the `println!` up, and the same three lines compile:

```rust
// src/main.rs
fn main() {
    let mut order = String::from("latte");
    let receipt = &order;
    println!("Receipt: {receipt}");
    let till = &mut order;
    till.push_str(" with oat milk");
    println!("Order: {order}");
}
```

```text
Receipt: latte
Order: latte with oat milk
```

`receipt` is last used on line 4, so its borrow is over before `till` starts writing. The rules
are about overlap in time: read first, then write, is fine.

> **You might think:** you can never have a `&` and a `&mut` to the same value in one function.
> **Actually:** you can, as long as they are **not in use at the same time**. The compiler looks
> at where each reference is last used.

## No dangling references

> **Key idea:** Rust never lets a reference **outlive** the value it points to.

A **dangling reference** points to memory that has already been freed. Here a function creates an
order and tries to return a reference to it:

```rust
// src/main.rs
fn new_order() -> &String {
    let order = String::from("tea");
    &order
}

fn main() {
    let order = new_order();
    println!("{order}");
}
```

```text
error[E0106]: missing lifetime specifier
 --> src\main.rs:1:19
  |
1 | fn new_order() -> &String {
  |                   ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but there is no value for it to be borrowed from
```

`order` is dropped when `new_order` ends, so a reference to it would point to freed memory. The
error talks about *lifetimes* (chapter 9), but its help line says the important part: there's
nothing for the reference to borrow from. Further down, the compiler suggests the fix: return the
`String` itself (`-> String`), which moves ownership out to the caller.

## Common mistakes

- **Forgetting `&` at the call.** `print_ticket(order)` with a `&String` parameter is a type error;
  write `print_ticket(&order)`.
- **`&mut` on a variable without `mut`.** The owner must be declared `let mut` before you can lend it
  for changing.
- **Reading and writing at the same time.** Finish using the shared reference, then take the
  mutable one, or the other way round.
- **Returning a reference to a local variable.** Return the owned value instead.

## Going further

- *The Rust Programming Language*, [References and Borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)
- *Compiler Error Index*, [E0502](https://doc.rust-lang.org/error_codes/E0502.html) and
  [E0499](https://doc.rust-lang.org/error_codes/E0499.html)

## Recap

- `&value` borrows for reading; `&mut value` borrows for changing; the owner keeps ownership.
- At any moment: many shared references, or one mutable reference, never both.
- A borrow lasts until the reference's last use.
- References can never outlive their value; return an owned value instead of a reference to a
  local.

**You now know how to lend values instead of giving them away.** Next, lesson 3.4 borrows just
part of a value: slices.
