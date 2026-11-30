---
slug: modules-in-files
title: "Modules in files"
topic: packages-and-modules
kind: task
summary: "Move the café library's modules into their own files: mod name; declarations, src/menu.rs, nested modules in folders, and the missing-file error."
goal: "Split a crate into one file per module with mod name;, nest a module in a folder, and fix the file-not-found-for-module error."
requires: [modules-and-privacy]
api: ["mod menu;", "src/menu.rs", "src/order/receipt.rs"]
tags: [modules, files, project-structure]
related: [modules-and-privacy, packages-and-crates, workspaces]
---
## Why you need it

> **Key idea:** one module per **file** keeps a growing crate easy to find your way around.

Lesson 7.2 put the `menu` and `order` modules in `src/lib.rs`. With stock, receipts and errors
still to come, that file would grow to hundreds of lines. Rust lets each module live in a file of its
own, while the module tree, the paths and the privacy rules stay exactly the same.

## Try it

You'll split the library from lesson 7.2 into files, then add a module inside `order`.

**Step 1. Declare the modules.** Replace the contents of `src/lib.rs` with two lines:

```rust
// src/lib.rs
pub mod menu;
pub mod order;
```

`mod menu;` with a semicolon instead of a `{ ... }` block tells the compiler: "the `menu` module
exists; its code is in another file". Until that file exists, the build fails:

```bash
cargo build
```

```text
error[E0583]: file not found for module `menu`
 --> src\lib.rs:1:1
  |
1 | pub mod menu;
  | ^^^^^^^^^^^^^
  |
  = help: to create the module `menu`, create file "src\menu.rs" or "src\menu\mod.rs"
```

**Step 2. Move the code.** Create `src/menu.rs` with what was *inside* `pub mod menu { ... }`, without
the `mod` line and its brackets:

```rust
// src/menu.rs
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
```

And `src/order.rs` the same way:

```rust
// src/order.rs
use crate::menu::MenuItem;

pub fn total_cents(items: &[MenuItem]) -> u32 {
    let mut total = 0;
    for item in items {
        total += item.price_cents();
    }
    total
}
```

**Step 3. Run it.** `src/main.rs` doesn't change at all:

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

The paths `cafe::menu::MenuItem` and `crate::menu::MenuItem` are the same as before: moving code into a
file doesn't change where it sits in the module tree.

**Step 4. A module inside a module.** Receipts belong to orders, so they become `order::receipt`.
Declare it at the top of `src/order.rs`:

```rust
// src/order.rs
pub mod receipt;

use crate::menu::MenuItem;

pub fn total_cents(items: &[MenuItem]) -> u32 {
    let mut total = 0;
    for item in items {
        total += item.price_cents();
    }
    total
}
```

The file for a child module goes in a **folder named after its parent**:

```rust
// src/order/receipt.rs
use super::total_cents;
use crate::menu::MenuItem;

pub fn print(items: &[MenuItem]) {
    for item in items {
        println!("{:<8} {:>4}", item.name, item.price_cents());
    }
    println!("{:<8} {:>4}", "Total", total_cents(items));
}
```

`super::total_cents` is the function in the parent module, `order` (lesson 7.2). Use it from
`main.rs`:

```rust
// src/main.rs
use cafe::menu::MenuItem;
use cafe::order::receipt;

fn main() {
    let items = [MenuItem::new("Latte", 350), MenuItem::new("Scone", 280)];
    receipt::print(&items);
}
```

```text
Latte     350
Scone     280
Total     630
```

## Where module files go

> **Key idea:** the file's place **mirrors** the module's path.

| Module path | File |
|---|---|
| `crate` | `src/lib.rs` |
| `crate::menu` | `src/menu.rs` |
| `crate::order` | `src/order.rs` |
| `crate::order::receipt` | `src/order/receipt.rs` |

The compiler finds each file only because a `mod` line declares it. A file that no `mod` mentions is
simply not part of the crate, and Rust ignores it.

There's an older layout you'll see in existing code: `src/order/mod.rs` instead of `src/order.rs`.
Both work (the error message in step 1 names both); don't mix the two styles for the same module.
The Rust Book points out the downside of the older style: a project ends up with many files all
called `mod.rs`, which is confusing when several are open in your editor.

> **You might think:** `mod menu;` is like `import` or `#include`: it pulls in a file.
> **Actually:** `mod` **declares** a module in the tree, once. Other files refer to it with paths and
> `use`; writing `mod menu;` a second time elsewhere would create a second, different module.

## Common mistakes

- **Keeping the `mod menu { ... }` wrapper in `menu.rs`.** The file already *is* the module; a
  wrapper creates `menu::menu`.
- **Creating a file but no `mod` line.** The compiler never looks at it.
- **Putting `receipt.rs` next to `order.rs`.** A child module's file goes in the parent's folder:
  `src/order/receipt.rs`.
- **Using `mod` to import.** Declare each module once with `mod`; everywhere else, `use` a path.

## Going further

- *The Rust Programming Language*, [Separating Modules into Different Files](https://doc.rust-lang.org/book/ch07-05-separating-modules-into-different-files.html)
- *The Rust Reference*, [Modules: module source filenames](https://doc.rust-lang.org/reference/items/modules.html#module-source-filenames)

## Recap

- `mod name;` declares a module whose code is in `src/name.rs` (or `src/name/mod.rs`).
- A module's file holds only its contents, not a `mod` wrapper.
- Child modules live in a folder named after the parent: `src/order/receipt.rs`.
- Moving code into files doesn't change paths or privacy.
- `mod` declares a module once; `use` brings names into scope.

**You now know how to lay out a crate across files.** Next, lesson 7.4 uses code from other people's
crates: dependencies.
