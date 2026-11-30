---
slug: modules-and-privacy
title: "Modules and privacy"
topic: packages-and-modules
kind: concept
summary: "Organize a crate into modules with mod, decide what is public with pub, refer to items by path, and shorten paths with use, as and pub use."
goal: "Group code into modules, make items and fields public or private, write crate:: and super:: paths, and bring names into scope with use and pub use."
requires: [packages-and-crates, structs, methods]
api: ["mod", "pub", "use"]
tags: [modules, privacy, paths, use]
related: [modules-in-files, packages-and-crates, custom-error-types]
---
## Why you need it

> **Key idea:** **modules** group related code inside a crate and decide what the rest may touch.

The café's library will soon hold the menu, orders, stock, receipts and errors. In one flat file,
every function can call every other one and change every field. A bug in the receipt code could
set a negative price, and nothing in the code says which parts are meant to be used from outside
and which are internal details.

Modules solve both problems. They give code a structure, like folders give files a structure, and
they draw a line around each group: only what's marked `pub` can be used from outside.

> **Module:** a named group of items (functions, structs, enums, other modules) inside a crate,
> declared with `mod`. Items in a module are private to it unless marked `pub`.

## Defining a module

> **Key idea:** `mod name { ... }` creates a module; **`pub`** opens up only what you choose.

```rust
// src/lib.rs
pub mod menu {
    pub struct MenuItem {
        pub name: String,
        price_cents: u32,
    }

    impl MenuItem {
        pub fn new(name: &str, price_cents: u32) -> Self {
            Self { name: String::from(name), price_cents }
        }

        pub fn price_cents(&self) -> u32 {
            self.price_cents
        }
    }
}
```

```rust
// src/main.rs
use cafe::menu::MenuItem;

fn main() {
    let latte = MenuItem::new("Latte", 350);
    println!("{}: {} cents", latte.name, latte.price_cents());
}
```

```text
Latte: 350 cents
```

Every `pub` matters here:

- `pub mod menu`: other crates (like `main.rs`) may use the module.
- `pub struct MenuItem`: the type is visible.
- `pub name`: the field is readable and writable from outside. `price_cents` has no `pub`, so it's
  **private**: only code inside the `menu` module can touch it.
- `pub fn new` and `pub fn price_cents`: the methods are callable from outside.

The `price_cents` method returns the price, but there is no way to *set* it from outside. Code
outside the module can't make a price negative or skip a check, because it can't reach the field:

```rust
// src/main.rs
use cafe::menu::MenuItem;

fn main() {
    let latte = MenuItem::new("Latte", 350);
    println!("{}", latte.price_cents);
}
```

```text
error[E0616]: field `price_cents` of struct `MenuItem` is private
 --> src\main.rs:5:26
  |
5 |     println!("{}", latte.price_cents);
  |                          ^^^^^^^^^^^ private field
```

A struct with a private field also can't be built with `MenuItem { ... }` outside its module, which
is why `new` exists. **Enums** work the other way: a `pub enum` makes all its variants public, since
an enum whose variants you can't use would be useless.

## Paths

> **Key idea:** a **path** names an item by its place in the module tree, like a file path.

Add an `order` module to the same `lib.rs`, below `menu`:

```rust
// src/lib.rs (continued)
pub mod order {
    use crate::menu::MenuItem;

    pub fn total_cents(items: &[MenuItem]) -> u32 {
        let mut total = 0;
        for item in items {
            total += item.price_cents();
        }
        total
    }
}
```

```rust
// src/main.rs
use cafe::menu::MenuItem;
use cafe::order;

fn main() {
    let items = [MenuItem::new("Latte", 350), MenuItem::new("Scone", 280)];
    println!("Total: {} cents", order::total_cents(&items));
}
```

```text
Total: 630 cents
```

The crate now forms a tree:

| Path | What it is |
|---|---|
| `crate` | the root of the library (`src/lib.rs`) |
| `crate::menu` | the `menu` module |
| `crate::menu::MenuItem` | the struct inside it |
| `crate::order::total_cents` | the function in `order` |

Paths start in one of these ways:

- **`crate::`** starts at the root of the current crate (inside the library).
- **`super::`** goes up one level, like `..` in a folder path: inside `order`, `super::menu::MenuItem`
  means the same as `crate::menu::MenuItem`.
- **`self::`** starts at the current module.
- **A crate's name**, such as `cafe::`, starts at another crate's root: that's how `main.rs` reaches
  the library.

## use, as and pub use

> **Key idea:** **`use`** creates a short name for a path in the current module.

`use crate::menu::MenuItem;` lets `order` write `MenuItem` instead of the full path. A `use` only
works in the module where it's written. The usual style: bring in the **type itself** for structs and
enums (`use cafe::menu::MenuItem;`), but the **module** for functions (`use cafe::order;` then
`order::total_cents`), so a reader sees where the function comes from.

Two names that clash can be renamed with `as`: `use std::fmt::Result as FmtResult;`.

`pub use` goes one step further: it re-exports a name, so users of your crate can reach it by a
shorter path. A line `pub use menu::MenuItem;` at the top of `lib.rs` lets `main.rs` write
`use cafe::MenuItem;`, while the code stays organized in the `menu` module inside.

## Common mistakes

- **A `pub` struct with private fields, built from outside.** `MenuItem { ... }` fails; provide a
  `pub fn new`.
- **Forgetting `pub` on the module.** A `pub fn` inside a private module is still unreachable from
  outside.
- **Expecting `use` to work in child modules.** Each module needs its own `use` lines.
- **Making every field `pub`.** Keep fields private when there are rules about their values.

## Going further

- *The Rust Programming Language*, [Defining Modules to Control Scope and Privacy](https://doc.rust-lang.org/book/ch07-02-defining-modules-to-control-scope-and-privacy.html),
  [Paths](https://doc.rust-lang.org/book/ch07-03-paths-for-referring-to-an-item-in-the-module-tree.html)
  and [the use keyword](https://doc.rust-lang.org/book/ch07-04-bringing-paths-into-scope-with-the-use-keyword.html)
- *The Rust Reference*, [Visibility and privacy](https://doc.rust-lang.org/reference/visibility-and-privacy.html)

## Recap

- `mod name { ... }` groups items; everything is private unless marked `pub`.
- A `pub struct` can keep fields private; a `pub enum` makes every variant public.
- Paths start with `crate::`, `super::`, `self::` or a crate's name.
- `use` creates a short name in the current module; `as` renames; `pub use` re-exports.
- Private fields plus public methods protect the rules about a type's values.

**You now know how to structure a crate and control what it shows.** Next, lesson 7.3 moves the
modules into files of their own.
