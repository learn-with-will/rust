---
slug: unsafe-rust
title: "Unsafe Rust"
topic: advanced-features
kind: concept
summary: "What unsafe allows and what it doesn't switch off: raw pointers, unsafe functions, safe APIs around unsafe code, unsafe extern, and the 2024 edition rules."
goal: "Name the five things unsafe allows, use raw pointers in unsafe blocks, wrap unsafe code in a safe function, and declare C functions in unsafe extern."
requires: [references-and-borrowing, slices, send-and-sync]
api: ["unsafe { ... }", "&raw const", "unsafe extern \"C\""]
tags: [unsafe, raw-pointers, ffi, safety]
related: [send-and-sync, references-and-borrowing, slices]
---
## Why you need it

> **Key idea:** **`unsafe`** marks code where **you**, not the compiler, guarantee memory safety.

Everything so far was **safe Rust**: the compiler proved it free of dangling pointers and data races.
But some correct programs can't be proven safe by those rules: talking to code written in C, talking
to hardware, or building new low-level types like `Vec` itself. For those, Rust has an escape hatch.
You'll rarely write `unsafe` in an application like the till, but every safe abstraction you use rests on
some, so it's worth knowing what it means.

## What unsafe allows

> **Key idea:** `unsafe` unlocks **five** extra abilities, and nothing else.

Inside an `unsafe` block (or function) you may:

1. dereference a **raw pointer**;
2. call an `unsafe` function or method;
3. read or change a mutable `static` variable;
4. implement an `unsafe` trait (such as `Send`, lesson 15.4);
5. read the fields of a `union`.

> **You might think:** `unsafe` turns off the borrow checker.
> **Actually:** every other check still applies, including types and the borrowing rules for
> references. `unsafe` only allows those five operations, and makes you responsible for using them
> correctly.

## Raw pointers

> **Key idea:** raw pointers (`*const T`, `*mut T`) are like references **without the guarantees**.

```rust
// src/main.rs
fn main() {
    let mut cups = 5;
    let read = &raw const cups;
    let write = &raw mut cups;
    unsafe {
        *write += 1;
        println!("cups: {}", *read);
    }
}
```

```text
cups: 6
```

`&raw const` and `&raw mut` create raw pointers. Creating them is safe; a raw pointer may point
anywhere, even to freed memory, and a `*const` and a `*mut` to the same value may exist together, which
the borrowing rules would never allow for references. **Using** them is what needs `unsafe`. Leave the
block out and the compiler stops you:

```rust
// src/main.rs
fn main() {
    let cups = 5;
    let read = &raw const cups;
    println!("{}", *read);
}
```

```text
error[E0133]: dereference of raw pointer is unsafe and requires unsafe block
 --> src\main.rs:4:20
  |
4 |     println!("{}", *read);
  |                    ^^^^^ dereference of raw pointer
  |
  = note: raw pointers may be null, dangling or unaligned; they can violate aliasing rules and cause data races: all of these are undefined behavior
```

**Undefined behaviour** is the price of getting it wrong: the program may crash, give wrong results, or
seem to work until it doesn't. Keeping `unsafe` blocks small makes them easy to check.

## A safe API around unsafe code

> **Key idea:** the usual pattern is a **safe function** whose small **unsafe** inside is checked by
> hand.

The till wants to split its table numbers into two halves and change both at once. Two `&mut` into one
slice would break the borrowing rules, even though the halves never overlap:

```rust
// src/main.rs
use std::slice;

fn split_tables(tables: &mut [u32], mid: usize) -> (&mut [u32], &mut [u32]) {
    let len = tables.len();
    assert!(mid <= len, "mid is past the end");
    let ptr = tables.as_mut_ptr();
    unsafe {
        (
            slice::from_raw_parts_mut(ptr, mid),
            slice::from_raw_parts_mut(ptr.add(mid), len - mid),
        )
    }
}

fn main() {
    let mut tables = [1, 2, 3, 4, 5];
    let (inside, terrace) = split_tables(&mut tables, 3);
    inside[0] = 10;
    terrace[0] = 40;
    println!("{tables:?}");
}
```

```text
[10, 2, 3, 40, 5]
```

The `assert!` guarantees both halves are inside the slice, and they can't overlap, so the unsafe part
is correct; callers get an ordinary safe function. The standard library offers exactly this as
`split_at_mut`, built the same way; in real code, use it. Unsafe functions themselves are declared
`unsafe fn`; in the 2024 edition, the risky operations inside one still need their own `unsafe { }`
block (the compiler warns otherwise), so every one stays visible.

## Calling C code

> **Key idea:** functions from other languages are declared in an **`unsafe extern`** block.

```rust
// src/main.rs
unsafe extern "C" {
    safe fn abs(input: i32) -> i32;
}

fn main() {
    println!("abs(-3) = {}", abs(-3));
}
```

```text
abs(-3) = 3
```

`abs` comes from the C standard library, which Rust programs link to. Rust can't check foreign code, so
declaring it is the risky step. In the **2024 edition** the block must be written `unsafe extern`
(plain `extern` is an error: "extern blocks must be unsafe"), and each item inside can be marked `safe`,
when you've checked it can't cause harm, or `unsafe`, so that callers need an `unsafe` block.

Two more 2024-edition rules you may meet: references to a `static mut` are refused by default (use
atomics or a `Mutex` instead), and attributes that can cause undefined behaviour are written
`#[unsafe(no_mangle)]`.

## Checking unsafe code

**Miri** is an official tool that runs your program in an interpreter and detects many kinds of
undefined behaviour, including those in unsafe code. It's available on the nightly toolchain;
its README explains how to install and run it.

## Common mistakes

- **Large `unsafe` blocks.** Keep them to the few lines that need it, with a comment saying why it's
  safe.
- **Using `unsafe` to silence the borrow checker.** References keep their rules inside `unsafe`; look for
  a safe design or an existing function like `split_at_mut`.
- **Plain `extern` blocks in the 2024 edition.** Write `unsafe extern`.
- **`static mut` for shared counters.** Use `AtomicU32` or `Mutex` (lesson 15.3).

## Going further

- *The Rust Programming Language*, [Unsafe Rust](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html)
- *The Rustonomicon*, [doc.rust-lang.org/nomicon](https://doc.rust-lang.org/nomicon/)
- *The Edition Guide*, [Unsafe extern blocks](https://doc.rust-lang.org/edition-guide/rust-2024/unsafe-extern.html)
  and [unsafe_op_in_unsafe_fn warning](https://doc.rust-lang.org/edition-guide/rust-2024/unsafe-op-in-unsafe-fn.html)
- [Miri](https://github.com/rust-lang/miri)

## Recap

- `unsafe` allows five operations, such as dereferencing raw pointers and calling unsafe functions;
  every other check stays on.
- Raw pointers (`&raw const`, `&raw mut`) are safe to create, unsafe to use.
- Wrap small, hand-checked unsafe code in safe functions, like `split_at_mut`.
- In the 2024 edition: `unsafe extern` blocks with `safe`/`unsafe` items, explicit `unsafe {}` inside
  unsafe functions, and no references to `static mut`.

**You've finished chapter 18: you've seen every corner of the language.** Next, chapter 19 uses two
crates almost every Rust program depends on, starting with Serde in lesson 19.1.
