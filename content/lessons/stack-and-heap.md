---
slug: stack-and-heap
title: "The stack and the heap"
topic: ownership
kind: concept
summary: "Where a program keeps its data: the fast, orderly stack and the flexible heap, and why a String lives on the heap while a string literal doesn't."
goal: "Explain the stack and the heap in plain words, what a pointer is, and how a String differs from a string literal."
requires: [functions, scalar-types]
api: ["String::from", "push_str"]
tags: [memory, stack, heap, pointer, string]
related: [ownership, strings, box-and-deref]
---
## Why you need it

> **Key idea:** to understand Rust's ownership rules, you first need to know **where** data lives.

When the till starts an order, it doesn't know how long the order will be. A customer may ask
for "latte", or "latte, extra hot, oat milk, no foam, in my own cup". The program needs memory that
can grow while it runs, and it must give that memory back when the order is done.

Every running program uses two areas of memory, the **stack** and the **heap**, and they work
very differently. In many languages you can ignore the difference. In Rust you can't, because
whether data sits on the stack or the heap decides how it behaves when you assign it or pass it to
a function. This lesson explains both; the next lesson, ownership, builds on it.

## The stack

> **Key idea:** the stack is **fast and orderly**, but it only takes data of a known, fixed size.

Think of the stack as a stack of trays at the café counter. You put a tray on top and take the top
one off; you never pull one out of the middle. Each time a function is called, its variables are
pushed onto the stack together; when the function ends, they are taken off again, all at once.

> **Stack:** an area of memory where values are added and removed in last-in, first-out order.
> Everything stored there must have a size known when compiling.

Because the place for the next value is always "on top", storing and freeing data on the stack is
very quick. But there is a catch: the compiler has to know how many bytes every value takes. A
`u32` is always 4 bytes, a `bool` 1, an array `[u32; 7]` 28. Those fit on the stack. A customer's
order text, whose length is only known while the program runs, doesn't.

## The heap

> **Key idea:** the heap gives out memory of **any size** while the program runs, and hands back an
> **address**.

> **Heap:** an area of memory for data whose size isn't known when compiling, or that must be able
> to grow. The program asks for a block of a certain size and gets back its address.

Asking for heap memory is like asking the café's host for a table for four: someone has to find a
free table big enough, note that it's taken, and tell you where it is. That address is called a
**pointer**.

> **Pointer:** a value that holds the address of other data in memory. A pointer has a fixed size,
> so it can be stored on the stack even when the data it points to is on the heap.

The heap is slower than the stack in two ways: finding free space takes work, and reading the data
means following the pointer to wherever it is. And heap memory has to be given back when nobody
needs it any more. Who gives it back, and when, is exactly the problem ownership solves.

| | Stack | Heap |
|---|---|---|
| Size of the data | known when compiling | can be decided while running |
| Adding and freeing | very fast | slower: free space must be found |
| Freed when | the function ends | someone says so |

## String: text that can grow

> **Key idea:** a `String` keeps a small, fixed-size **handle** on the stack and its **text** on the
> heap.

So far the till's text has been in quotes, like `"Latte"`. That is a **string literal**: its text is
written into the program file itself when it's compiled, so it can never change. For text that
changes, Rust has the `String` type:

```rust
// src/main.rs
fn main() {
    let greeting = "Welcome";
    let mut order = String::from("Latte");
    order.push_str(", extra hot");
    println!("{greeting}! Order: {order}");
    println!("Length: {}, capacity: {}", order.len(), order.capacity());
}
```

```text
Welcome! Order: Latte, extra hot
Length: 16, capacity: 16
```

`String::from("Latte")` asks the heap for memory and copies "Latte" into it. `push_str` adds more
text; if the block is too small, the `String` asks for a bigger one. On the stack, the `order`
variable itself only holds three numbers:

| Part | What it is | Where |
|---|---|---|
| pointer | the address of the text | stack |
| length | bytes of text in use (16) | stack |
| capacity | bytes the heap block can hold | stack |
| the text | "Latte, extra hot" | heap |

**Length** is how much text there is; **capacity** is how much fits before the `String` has to ask
for a bigger block. The exact capacity is up to Rust's implementation and may differ.

A string literal can't grow, and the compiler says so:

```rust
// src/main.rs
fn main() {
    let greeting = "Welcome";
    greeting.push_str("!");
}
```

```text
error[E0599]: no method named `push_str` found for reference `&str` in the current scope
 --> src\main.rs:3:14
  |
3 |     greeting.push_str("!");
  |              ^^^^^^^^ method not found in `&str`
```

A string literal's type is `&str`, which lessons 3.4 and 5.2 explain. For now: literals are fixed
text built into the program; `String` is text on the heap that can change.

## Freeing heap memory

> **Key idea:** heap memory must be freed **exactly once**, at the right moment.

Stack memory takes care of itself: when a function ends, its part of the stack is gone. Heap
memory doesn't. If the till never frees the text of old orders, it uses more memory every hour.
If it frees an order's text and then prints it anyway, it prints whatever now lives at that
address. If two parts of the program both free the same text, memory gets corrupted.

Lesson 1.1 showed the three ways languages handle this: a garbage collector, freeing by hand, or
Rust's ownership rules. The next lesson shows those rules in action on the `String` you just
met.

## Common mistakes

- **Expecting a string literal to change.** `"Welcome"` is fixed; use `String::from` for text that
  changes.
- **Thinking every value is on the heap.** Numbers, `bool`, `char` and arrays of them live on the
  stack. Only types like `String`, whose size can change, put their data on the heap.
- **Confusing length and capacity.** `len()` is the text in use; `capacity()` is room reserved,
  which may be more.

## Going further

- *The Rust Programming Language*, [What Is Ownership?](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)
  (the stack and the heap, and the `String` type)
- *Standard library*, [`String`](https://doc.rust-lang.org/std/string/struct.String.html)

## Recap

- The stack is fast and orderly but only takes values whose size is known when compiling.
- The heap gives out memory of any size while the program runs and returns a pointer to it.
- A `String` keeps a pointer, a length and a capacity on the stack, and its text on the heap.
- A string literal is fixed text inside the program; its type is `&str`.
- Heap memory must be freed exactly once, which is what ownership takes care of.

**You now know where a program's data lives.** Next, lesson 3.2 shows the rules that decide when
Rust frees it: ownership.
