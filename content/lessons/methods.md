---
slug: methods
title: "Methods"
topic: structs-and-enums
kind: concept
summary: "Give MenuItem behaviour of its own with impl blocks: methods that read, change or consume self, and associated functions like MenuItem::new."
goal: "Write methods taking &self, &mut self and self, write an associated function such as new, use Self, and call methods with the dot."
requires: [structs, references-and-borrowing]
api: ["impl", "&self", "Self"]
tags: [methods, impl, associated-functions, self]
related: [structs, enums, traits]
---
## Why you need it

> **Key idea:** a **method** is a function that belongs to a type and works on one of its values.

The till keeps writing the same small pieces of code around menu items: the price with milk, a
price label in euros, a price rise. As free-standing functions they float around the program, and
a reader has to search for everything that can be done with a `MenuItem`.

Rust lets you attach functions to a type. They are written in one place, next to the struct, and
called with a dot, like `latte.with_milk()`. You've already called methods: `order.push_str(...)`
and `name.len()` are methods of `String`.

## impl blocks and &self

> **Key idea:** methods live in an `impl` block, and their first parameter is **`self`**, the value
> they were called on.

```rust
// src/main.rs
struct MenuItem {
    name: String,
    price_cents: u32,
}

impl MenuItem {
    fn with_milk(&self) -> u32 {
        self.price_cents + 50
    }

    fn label(&self) -> String {
        let (euros, cents) = (self.price_cents / 100, self.price_cents % 100);
        format!("{}: {euros}.{cents:02} euros", self.name)
    }
}

fn main() {
    let latte = MenuItem { name: String::from("Latte"), price_cents: 350 };
    println!("{}", latte.label());
    println!("With milk: {} cents", latte.with_milk());
}
```

```text
Latte: 3.50 euros
With milk: 400 cents
```

- **`impl MenuItem { ... }`** ("implementation") holds everything defined for `MenuItem`.
- **`&self`** is short for `self: &Self`, and `Self` means "the type this `impl` is for". So
  `with_milk` borrows the item for reading, exactly like a `&MenuItem` parameter (lesson 3.3).
- **`self.price_cents`** reads a field of the value the method was called on.
- **`format!`** works like `println!` but returns the text as a `String` instead of printing it.

## Three kinds of self

> **Key idea:** the first parameter says whether a method **reads**, **changes** or **takes over**
> the value.

```rust
// src/main.rs
struct MenuItem {
    name: String,
    price_cents: u32,
}

impl MenuItem {
    fn raise_price(&mut self, cents: u32) {
        self.price_cents += cents;
    }

    fn into_name(self) -> String {
        self.name
    }
}

fn main() {
    let mut tea = MenuItem { name: String::from("Tea"), price_cents: 220 };
    tea.raise_price(20);
    println!("Tea now costs {} cents", tea.price_cents);
    let name = tea.into_name();
    println!("Removed from the menu: {name}");
}
```

```text
Tea now costs 240 cents
Removed from the menu: Tea
```

| First parameter | The method | After the call |
|---|---|---|
| `&self` | reads the value | caller still has it |
| `&mut self` | changes it | caller still has it |
| `self` | takes ownership | caller can't use it |

`raise_price` needs `&mut self`, so it can only be called on a `let mut` variable; on a plain `let`
it's error E0596 from lesson 3.5. `into_name` takes `self`, so the `MenuItem` moves into the method,
which gives back just its name. Using `tea` after that is the "borrow of moved value" error. Most
methods take `&self`; methods that take `self` are for turning a value into something else.

## The dot does the borrowing

> **Key idea:** with the dot, Rust adds the `&` or `&mut` **for you**.

`tea.raise_price(20)` really calls `MenuItem::raise_price(&mut tea, 20)`. Rust sees that the method
wants `&mut self` and borrows `tea` that way automatically. That's why you never write
`(&mut tea).raise_price(20)`. It is called **automatic referencing**, and it keeps method calls
short while the borrowing rules still apply in full.

## Associated functions

> **Key idea:** a function in an `impl` **without** `self` is an associated function, called with
> `::`.

```rust
// src/main.rs
#[derive(Debug)]
struct MenuItem {
    name: String,
    price_cents: u32,
}

impl MenuItem {
    fn new(name: &str, price_cents: u32) -> Self {
        Self { name: String::from(name), price_cents }
    }
}

impl MenuItem {
    fn is_cheap(&self) -> bool {
        self.price_cents < 300
    }
}

fn main() {
    let espresso = MenuItem::new("Espresso", 250);
    println!("{espresso:?}");
    println!("{} is cheap: {}", espresso.name, espresso.is_cheap());
}
```

```text
MenuItem { name: "Espresso", price_cents: 250 }
Espresso is cheap: true
```

`new` has no `self`: there is no menu item yet, it creates one. You call it on the type with `::`,
as in `MenuItem::new(...)`, just like `String::from(...)`. Rust has no special constructors; `new`
is only a naming convention, and an associated function that returns `Self` is how instances are
usually made.

The example also shows that a type can have **several `impl` blocks**. One is usually enough;
more become useful with traits (chapter 8).

> **You might think:** `new` is a keyword, as in Java or C#.
> **Actually:** it's an ordinary associated function. You could call it `create`; `new` is just what
> everyone expects to find.

## Common mistakes

- **Forgetting `self`.** Without it, a function in the `impl` is associated: `latte.price()` fails;
  call `MenuItem::price(...)` or add `&self`.
- **`&self` where the method changes a field.** Use `&mut self`, and call it on a `let mut` value.
- **Taking `self` by accident.** The value is gone after the call; take `&self` unless the method
  really consumes it.
- **Calling an associated function with a dot.** Use `MenuItem::new(...)`, not `latte.new(...)`.

## Going further

- *The Rust Programming Language*, [Methods](https://doc.rust-lang.org/book/ch05-03-method-syntax.html)
- *Standard library*, [`format!`](https://doc.rust-lang.org/std/macro.format.html)

## Recap

- Methods are defined in `impl Type { ... }` and called with a dot.
- `&self` reads, `&mut self` changes, `self` takes ownership of the value.
- The dot borrows automatically, as the method's first parameter asks.
- Functions without `self` are associated functions, called with `Type::name`; `new` is the usual
  constructor name, returning `Self`.
- `format!` builds a `String` the way `println!` prints.

**You now know how to give your types behaviour.** Next, lesson 4.3 defines types that can be one
of several things: enums.
