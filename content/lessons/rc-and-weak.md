---
slug: rc-and-weak
title: "Rc and Weak"
topic: smart-pointers
kind: concept
summary: "Give one value several owners with Rc<T> and reference counting, see why Rc data is read-only, and use Weak<T> for references that don't keep a value alive."
goal: "Share a value with Rc::new and Rc::clone, read the reference counts, explain why Rc gives only shared access, and use Weak with downgrade and upgrade."
requires: [box-and-deref, drop-trait, references-and-borrowing]
api: ["Rc::clone", "Rc::strong_count", "Weak::upgrade"]
tags: [rc, weak, reference-counting, ownership]
related: [refcell, mutex-and-arc, send-and-sync]
---
## Why you need it

> **Key idea:** **`Rc<T>`** lets several parts of a program **own the same value** together.

Two tills at the counter use the same menu. Which one owns it? Neither, really: the menu should live as
long as **any** till still uses it. A reference (`&Menu`) needs one clear owner that outlives both
tills, which is awkward when tills open and close at different times. Cloning the menu for each till
wastes memory and lets the copies drift apart.

> **Reference counting:** keeping a count of how many owners a value has, and freeing it when the
> count reaches zero. `Rc<T>` ("reference counted") does this.

## Sharing with Rc

> **Key idea:** **`Rc::clone`** adds an owner; dropping an owner removes one; the value lives while the
> count is above zero.

```rust
// src/main.rs
use std::rc::Rc;

struct Menu {
    items: Vec<&'static str>,
}

struct Till {
    number: u8,
    menu: Rc<Menu>,
}

fn main() {
    let menu = Rc::new(Menu { items: vec!["latte", "tea"] });
    println!("owners: {}", Rc::strong_count(&menu));
    let till1 = Till { number: 1, menu: Rc::clone(&menu) };
    {
        let till2 = Till { number: 2, menu: Rc::clone(&menu) };
        println!("owners: {}", Rc::strong_count(&menu));
        println!("Till {} sells {} drinks", till2.number, till2.menu.items.len());
    }
    println!("owners: {}", Rc::strong_count(&menu));
    println!("Till {} sells {:?}", till1.number, till1.menu.items);
}
```

```text
owners: 1
owners: 3
Till 2 sells 2 drinks
owners: 2
Till 1 sells ["latte", "tea"]
```

- `Rc::new` puts the menu on the heap together with a counter, starting at 1.
- `Rc::clone(&menu)` doesn't copy the menu: it returns another pointer to the same one and adds 1 to
  the count. (`menu.clone()` does the same; `Rc::clone` is the usual style, so readers know it's
  cheap.)
- When `till2` goes out of scope, its `Rc` is dropped and the count goes down.
- The menu itself is freed only when the last `Rc` is dropped.

`Rc` derefs to the inner value (lesson 14.1), so `till1.menu.items` just works.

## Rc data is read-only

> **Key idea:** `Rc<T>` gives **shared** access only, so you can't change the value through it.

```rust
// src/main.rs
use std::rc::Rc;

fn main() {
    let menu = Rc::new(vec!["latte", "tea"]);
    let shared = Rc::clone(&menu);
    menu.push("mocha");
    println!("{shared:?}");
}
```

```text
error[E0596]: cannot borrow data in an `Rc` as mutable
 --> src\main.rs:6:5
  |
6 |     menu.push("mocha");
  |     ^^^^ cannot borrow as mutable
  |
  = help: trait `DerefMut` is required to modify through a dereference, but it is not implemented for `Rc<Vec<&str>>`
```

Several owners means several readers, and lesson 3.3's rule says: many readers **or** one writer.
Allowing a change through one `Rc` would change what all the others see behind their backs. Lesson 14.4
shows the tool for shared values that must change: `RefCell`.

`Rc` is also for **one thread only**; the compiler refuses to send it to another thread (lesson 15.4
explains why, and `Arc` is the thread-safe version).

## Weak references

> **Key idea:** a **`Weak<T>`** points to an `Rc` value **without owning it**, so it doesn't keep the
> value alive.

The café's menu screen shows the current menu, but shouldn't keep an old menu alive after the tills
switch to a new one:

```rust
// src/main.rs
use std::rc::{Rc, Weak};

fn show(screen: &Weak<String>) {
    match screen.upgrade() {
        Some(menu) => println!("Screen shows: {menu}"),
        None => println!("Screen: menu is gone"),
    }
}

fn main() {
    let menu = Rc::new(String::from("Winter menu"));
    let screen: Weak<String> = Rc::downgrade(&menu);
    println!("strong {}, weak {}", Rc::strong_count(&menu), Rc::weak_count(&menu));
    show(&screen);
    drop(menu);
    show(&screen);
}
```

```text
strong 1, weak 1
Screen shows: Winter menu
Screen: menu is gone
```

`Rc::downgrade` makes a `Weak` pointer, counted separately as the **weak** count. Only strong owners
keep the value alive. Because the value may already be gone, a `Weak` can't be used directly:
`upgrade()` returns `Some(Rc)` while it exists and `None` afterwards.

## Reference cycles

> **Key idea:** two `Rc`s that own **each other** never reach a count of zero, so they **leak**.

If the menu owned an `Rc` to its screen, and the screen an `Rc` to the menu, each would keep the other's
count at 1 or more forever: neither would ever be dropped. The Rust Book puts it this way: Rust's
memory safety guarantees make it difficult, but not impossible, to create memory that is never
cleaned up. Lesson 14.4 builds such a cycle and shows that its `drop` never runs.

The rule of thumb: ownership should point one way. Let a parent own its children with `Rc`, and
children point back to the parent with `Weak`.

> **You might think:** Rust programs can't leak memory.
> **Actually:** Rust prevents **using** freed memory, but a reference cycle of `Rc`s can leak memory,
> and that's not considered unsafe. `Weak` breaks such cycles.

## Common mistakes

- **Using `Rc` when one owner is clear.** A plain owned value or a reference is simpler.
- **Expecting to change data through `Rc`.** It's shared and read-only; combine it with `RefCell`.
- **Two-way `Rc` links.** They form a cycle and leak; make one direction `Weak`.
- **Using `Rc` across threads.** It doesn't compile; use `Arc` (lesson 15.3).

## Going further

- *The Rust Programming Language*, [Rc<T>, the Reference Counted Smart Pointer](https://doc.rust-lang.org/book/ch15-04-rc.html)
  and [Reference Cycles Can Leak Memory](https://doc.rust-lang.org/book/ch15-06-reference-cycles.html)
- *Standard library*, [`std::rc`](https://doc.rust-lang.org/std/rc/index.html)

## Recap

- `Rc<T>` shares one value among several owners and frees it when the last owner is dropped.
- `Rc::clone` adds an owner cheaply; `Rc::strong_count` shows how many there are.
- Data behind an `Rc` is read-only, and `Rc` works in one thread only.
- `Weak<T>` (from `Rc::downgrade`) doesn't keep the value alive; `upgrade()` returns an `Option`.
- `Rc` cycles leak memory; point back with `Weak`.

**You now know how to give a value several owners.** Next, lesson 14.4 makes shared values changeable
with `RefCell`.
