---
slug: drop-trait
title: "The Drop trait"
topic: smart-pointers
kind: concept
summary: "Run your own code when a value goes out of scope with the Drop trait: when it runs, in which order, and how to drop a value early with std::mem::drop."
goal: "Implement Drop, predict the order values are dropped in, drop a value early with drop(value), and explain why .drop() can't be called directly."
requires: [box-and-deref, ownership, traits]
api: ["impl Drop", "fn drop(&mut self)", "std::mem::drop"]
tags: [drop, raii, cleanup, scope]
related: [ownership, mutex-and-arc, thread-pool]
---
## Why you need it

> **Key idea:** `Drop` lets a type **clean up after itself** automatically, at the moment it's dropped.

At closing time each till session must print the day's total and release the cash drawer. If that
depends on someone remembering to call `close()`, one day it won't happen: an early `return`, an
error with `?`, a panic. Rust already frees memory automatically when an owner goes out of scope
(lesson 3.2). The `Drop` trait lets your types hook into that same moment.

> **Drop trait:** a trait with one method, `drop`, that Rust calls automatically just before a value
> is freed. It's where cleanup code goes.

## Implementing Drop

> **Key idea:** `drop` runs at the **end of the owner's scope**, with no call in your code.

```rust
// src/main.rs
struct TillSession {
    till: u8,
    takings: u32,
}

impl Drop for TillSession {
    fn drop(&mut self) {
        println!("Till {} closed: {} cents", self.till, self.takings);
    }
}

fn main() {
    let mut morning = TillSession { till: 1, takings: 0 };
    morning.takings += 350;
    {
        let evening = TillSession { till: 2, takings: 220 };
        println!("Evening till {} open", evening.till);
    }
    println!("Back in main");
}
```

```text
Evening till 2 open
Till 2 closed: 220 cents
Back in main
Till 1 closed: 350 cents
```

`evening` goes out of scope at the end of the inner block, so its `drop` runs there; `morning` lasts
until the end of `main`. Rust's own types work this way too: `String`, `Vec` and `Box` free their heap
memory in their `Drop` implementations. Tying cleanup to scope like this is often called **RAII**
("resource acquisition is initialization"), a name from C++.

## Drop order

> **Key idea:** values in one scope are dropped in **reverse order** of creation.

```rust
// src/main.rs
struct Note(&'static str);

impl Drop for Note {
    fn drop(&mut self) {
        println!("dropping {}", self.0);
    }
}

fn main() {
    let _first = Note("first");
    let _second = Note("second");
    let _third = Note("third");
    println!("end of main");
}
```

```text
end of main
dropping third
dropping second
dropping first
```

The last value created is dropped first, so a value can safely rely on anything created before it.
The fields of a struct are dropped after the struct's own `drop`, in the order they are declared.
(Names starting with `_` tell the compiler you won't use the variable, without letting it drop the
value straight away; a plain `_` would.)

## Dropping early

> **Key idea:** `drop(value)` ends a value's life **now**, by taking ownership of it.

You might want to close a till before the end of the function, to free the cash drawer for the next
shift. Calling the method yourself isn't allowed:

```rust
// src/main.rs
struct TillSession {
    till: u8,
}

impl Drop for TillSession {
    fn drop(&mut self) {
        println!("Till {} closed", self.till);
    }
}

fn main() {
    let session = TillSession { till: 1 };
    session.drop();
}
```

```text
error[E0040]: explicit use of destructor method
  --> src\main.rs:13:13
   |
13 |     session.drop();
   |             ^^^^ explicit destructor calls not allowed
   |
help: consider using `drop` function
   |
13 -     session.drop();
13 +     drop(session);
   |
```

If you could call `session.drop()`, Rust would still drop `session` again at the end of `main`: a
double clean-up. The standard function `std::mem::drop` (always available as plain `drop`) solves
this. It takes the value **by ownership**, and since its body is empty, the value goes out of scope
inside it:

```rust
// src/main.rs
struct TillSession {
    till: u8,
}

impl Drop for TillSession {
    fn drop(&mut self) {
        println!("Till {} closed", self.till);
    }
}

fn main() {
    let session = TillSession { till: 1 };
    drop(session);
    println!("Next shift can start");
}
```

```text
Till 1 closed
Next shift can start
```

After `drop(session)`, using `session` is the "use of moved value" error: ownership rules make sure
nothing touches a value that was cleaned up.

## Common mistakes

- **Calling `.drop()` yourself.** Error E0040; use `drop(value)`.
- **Binding to plain `_`.** `let _ = Note("x");` drops the value immediately; use a name like `_note`.
- **Expecting `Drop` to run on `process::exit` or `panic = "abort"`.** They end the program without
  running destructors (lessons 6.1 and 13.1).
- **Relying on drop for something that must succeed.** `drop` can't return an error; offer an explicit
  method like `close()` that returns `Result`, and keep `drop` as a safety net.

## Going further

- *The Rust Programming Language*, [Running Code on Cleanup with the Drop Trait](https://doc.rust-lang.org/book/ch15-03-drop.html)
- *The Rust Reference*, [Destructors](https://doc.rust-lang.org/reference/destructors.html)
- *Standard library*, [`Drop`](https://doc.rust-lang.org/std/ops/trait.Drop.html) and
  [`std::mem::drop`](https://doc.rust-lang.org/std/mem/fn.drop.html)

## Recap

- `impl Drop for Type { fn drop(&mut self) { ... } }` runs cleanup when a value is dropped.
- Values in a scope are dropped in reverse order of creation.
- `.drop()` can't be called directly (E0040); `drop(value)` takes ownership and drops it early.
- Destructors don't run on `process::exit` or an abort.

**You now know how a Rust type cleans up after itself.** Next, lesson 14.3 lets one value have several
owners: `Rc`.
