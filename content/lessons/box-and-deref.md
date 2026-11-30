---
slug: box-and-deref
title: "Box and Deref"
topic: smart-pointers
kind: concept
summary: "Box<T> puts a value on the heap with one owner and makes recursive types possible; Deref and deref coercion let smart pointers act like references."
goal: "Store a value in a Box, build a recursive type with Box, implement Deref for your own pointer type, and explain deref coercion."
requires: [stack-and-heap, enums, traits]
api: ["Box::new", "Deref", "*value"]
tags: [box, heap, smart-pointers, deref, recursion]
related: [drop-trait, rc-and-weak, trait-objects]
---
## Why you need it

> **Key idea:** a **smart pointer** is a value that points to data **and** manages it, like `String`
> and `Vec` already do.

A drink at the café can be built up: a latte, plus oat milk, plus an extra shot, plus syrup. Each extra
wraps the drink before it. Modelled as an enum, a drink contains another drink, and that turns out to
be a problem the compiler won't accept as written. The fix is the simplest smart pointer, `Box<T>`.

> **Smart pointer:** a struct that acts like a reference (it points to data) but also owns the data and
> adds behaviour, such as freeing it when it's dropped. `String`, `Vec<T>` and `Box<T>` are all smart
> pointers.

## Box<T>

> **Key idea:** `Box::new(value)` moves a value **to the heap**; the box itself is a small pointer on the
> stack.

```rust
// src/main.rs
fn main() {
    let price = Box::new(350);
    println!("Boxed price: {price}");
    let with_milk = *price + 50;
    println!("With milk: {with_milk}");
}
```

```text
Boxed price: 350
With milk: 400
```

`price` owns the number on the heap; when `price` goes out of scope, both the box and the number are
freed, like any owned value (lesson 3.2). `*price` follows the pointer to the value: the dereference
operator from lesson 5.1. Boxing a single number is pointless in real code. Boxes earn their place in
three situations: types whose size can't be known when compiling (next section), large values you want
to move without copying them, and trait objects (lesson 17.1).

## Recursive types

> **Key idea:** a type can't contain **itself** directly, but it can contain a **Box** of itself.

```rust
// src/main.rs
enum Drink {
    Base(String, u32),
    Extra(String, u32, Drink),
}

fn main() {}
```

```text
error[E0072]: recursive type `Drink` has infinite size
 --> src\main.rs:1:1
  |
1 | enum Drink {
  | ^^^^^^^^^^
2 |     Base(String, u32),
3 |     Extra(String, u32, Drink),
  |                        ----- recursive without indirection
  |
help: insert some indirection (e.g., a `Box`, `Rc`, or `&`) to break the cycle
  |
3 |     Extra(String, u32, Box<Drink>),
  |                        ++++     +
```

To lay out a `Drink` in memory, Rust must know its size. An `Extra` contains a `Drink`, which may be an
`Extra` containing a `Drink`... the size would be infinite. A `Box<Drink>` is always the size of one
pointer, whatever it points to, so the help line's fix works:

```rust
// src/main.rs
enum Drink {
    Base(String, u32),
    Extra(String, u32, Box<Drink>),
}

fn summary(drink: &Drink) -> (String, u32) {
    match drink {
        Drink::Base(name, cents) => (name.clone(), *cents),
        Drink::Extra(name, cents, inner) => {
            let (text, total) = summary(inner);
            (format!("{text} + {name}"), total + cents)
        }
    }
}

fn main() {
    let latte = Drink::Base(String::from("latte"), 350);
    let with_oat = Drink::Extra(String::from("oat milk"), 50, Box::new(latte));
    let order = Drink::Extra(String::from("extra shot"), 70, Box::new(with_oat));
    let (text, total) = summary(&order);
    println!("{text}: {total} cents");
}
```

```text
latte + oat milk + extra shot: 470 cents
```

`summary` calls itself for the drink inside each extra: a recursive function for a recursive type.
It returns a tuple with the description so far and the total. `summary(inner)` passes a `&Box<Drink>` where a `&Drink` is expected, and that works thanks to the next
idea.

## The Deref trait

> **Key idea:** a type that implements **`Deref`** can be used with `*`, like a reference.

```rust
// src/main.rs
use std::ops::Deref;

struct Labeled<T> {
    label: &'static str,
    value: T,
}

impl<T> Deref for Labeled<T> {
    type Target = T;

    fn deref(&self) -> &T {
        &self.value
    }
}

fn main() {
    let price = Labeled { label: "latte", value: 350 };
    println!("{}: {}", price.label, *price + 50);
}
```

```text
latte: 400
```

`Deref` has one method, `deref`, which returns a reference to the inner value; `type Target` says what
that value's type is. Then `*price` means `*(price.deref())`. `Box`, `String` and `Vec` all implement
`Deref`: that's how `*` works on a box.

## Deref coercion

> **Key idea:** where a reference of another type is expected, Rust **calls `deref` for you**, as often
> as needed.

```rust
// src/main.rs
fn print_name(name: &str) {
    println!("Name: {name}");
}

fn main() {
    let boxed = Box::new(String::from("flat white"));
    print_name(&boxed);
}
```

```text
Name: flat white
```

`&boxed` is a `&Box<String>`. `Box<String>` derefs to `String`, and `String` derefs to `str`, so Rust
turns `&Box<String>` into `&str` automatically. This is **deref coercion**, and it's the reason
`&String` could be passed where `&str` was wanted since lesson 3.4. It happens when compiling, so it
costs nothing at run time. (`DerefMut` does the same for `&mut`.)

## Common mistakes

- **Boxing values for no reason.** A plain value or a reference is usually enough; box when the size
  is unknown or the type is recursive.
- **A recursive type without indirection.** Error E0072; wrap the inner value in `Box`.
- **Forgetting `*` when you need the value.** `price + 50` with a boxed `price` doesn't add; write
  `*price + 50`.
- **Using `Deref` for unrelated conversions.** It's meant for pointer-like wrappers; use `From` (lesson
  8.4) for conversions.

## Going further

- *The Rust Programming Language*, [Using Box<T> to Point to Data on the Heap](https://doc.rust-lang.org/book/ch15-01-box.html)
  and [Treating Smart Pointers Like Regular References](https://doc.rust-lang.org/book/ch15-02-deref.html)
- *Standard library*, [`Box`](https://doc.rust-lang.org/std/boxed/struct.Box.html) and
  [`Deref`](https://doc.rust-lang.org/std/ops/trait.Deref.html)

## Recap

- `Box<T>` owns a value on the heap; the box is a pointer-sized value on the stack.
- Recursive types need indirection: `Extra(String, u32, Box<Drink>)` (error E0072 otherwise).
- `Deref` lets `*` reach the inner value; `type Target` names its type.
- Deref coercion turns `&Box<String>` into `&String` and `&str` where needed, at no run-time cost.

**You now know the simplest smart pointer and how pointers act like references.** Next, lesson 14.2
runs code when a value is dropped.
