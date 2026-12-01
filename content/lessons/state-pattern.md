---
slug: state-pattern
title: "The state pattern"
topic: trait-objects-and-patterns
kind: concept
summary: "Model an order's life (placed, paid, served) two ways: states as trait objects, as in object-oriented languages, and states as types that the compiler checks."
goal: "Implement the state pattern with Box<dyn State> and self: Box<Self>, then encode states as separate types, and compare what each catches and costs."
requires: [trait-objects, methods, ownership]
api: ["self: Box<Self>", "Box<dyn State>", "fn pay(self) -> PaidOrder"]
tags: [design-patterns, state, trait-objects, type-state]
related: [trait-objects, enums, cafe-order-server]
---
## Why you need it

> **Key idea:** some values move through **states**, and each state allows **different actions**.

A café order is placed, then paid, then served. Serving an order that hasn't been paid is a mistake;
so is paying twice. With a plain `status` field, every method must remember to check it, and forgetting
once lets an unpaid latte out of the door.

The **state pattern** gives each state its own behaviour. The Rust Book builds it twice, once the way
object-oriented languages do and once using Rust's type system. This lesson does the same with an
order.

## States as trait objects

> **Key idea:** the order holds its current state as a **`Box<dyn State>`**; each state decides what
> the next one is.

```rust
// src/main.rs
trait State {
    fn pay(self: Box<Self>) -> Box<dyn State>;
    fn serve(self: Box<Self>) -> Box<dyn State>;
    fn label(&self) -> &'static str;
}

struct Placed;
struct Paid;
struct Served;

impl State for Placed {
    fn pay(self: Box<Self>) -> Box<dyn State> {
        Box::new(Paid)
    }
    fn serve(self: Box<Self>) -> Box<dyn State> {
        self
    }
    fn label(&self) -> &'static str {
        "placed"
    }
}
```

`self: Box<Self>` means the method takes ownership of the **boxed** state, so it can return a
different one; the old state is consumed. `Placed` changes to `Paid` on `pay`, and ignores `serve` by
returning itself. The other two states:

```rust
// src/main.rs (continued)
impl State for Paid {
    fn pay(self: Box<Self>) -> Box<dyn State> {
        self
    }
    fn serve(self: Box<Self>) -> Box<dyn State> {
        Box::new(Served)
    }
    fn label(&self) -> &'static str {
        "paid"
    }
}

impl State for Served {
    fn pay(self: Box<Self>) -> Box<dyn State> {
        self
    }
    fn serve(self: Box<Self>) -> Box<dyn State> {
        self
    }
    fn label(&self) -> &'static str {
        "served"
    }
}
```

The order wraps the state. It keeps it in an `Option` so a method can take it out, transform it and put
the new one back:

```rust
// src/main.rs (continued)
struct Order {
    state: Option<Box<dyn State>>,
}

impl Order {
    fn new() -> Self {
        Order { state: Some(Box::new(Placed)) }
    }
    fn pay(&mut self) {
        if let Some(s) = self.state.take() {
            self.state = Some(s.pay());
        }
    }
    fn serve(&mut self) {
        if let Some(s) = self.state.take() {
            self.state = Some(s.serve());
        }
    }
    fn label(&self) -> &'static str {
        self.state.as_ref().map_or("unknown", |s| s.label())
    }
}
```

```rust
// src/main.rs (continued)
fn main() {
    let mut order = Order::new();
    order.serve();
    println!("After serve: {}", order.label());
    order.pay();
    order.serve();
    println!("After pay and serve: {}", order.label());
}
```

```text
After serve: placed
After pay and serve: served
```

Serving the unpaid order did nothing: the `Placed` state ignored it. That's safe, but only **at run
time**, and silently: the mistake in `main` compiled fine. Adding a state means adding a type and
touching only the states it connects to, which is the pattern's strength.

## States as types

> **Key idea:** make each state its **own type**, with only the methods that state allows, and the
> compiler refuses wrong steps.

```rust
// src/main.rs
struct PlacedOrder {
    drink: String,
}
struct PaidOrder {
    drink: String,
}
struct ServedOrder {
    drink: String,
}

impl PlacedOrder {
    fn pay(self) -> PaidOrder {
        PaidOrder { drink: self.drink }
    }
}

impl PaidOrder {
    fn serve(self) -> ServedOrder {
        ServedOrder { drink: self.drink }
    }
}
```

```rust
// src/main.rs (continued)
fn main() {
    let order = PlacedOrder { drink: String::from("latte") };
    let served = order.pay().serve();
    println!("Served: {}", served.drink);
}
```

```text
Served: latte
```

`pay` takes `self`, so the `PlacedOrder` is consumed and a `PaidOrder` comes back. There is no `serve`
on `PlacedOrder` at all. Try `PlacedOrder { drink: String::from("tea") }.serve()` and the program
doesn't compile:

```rust
// src/main.rs (continued)
fn early() {
    let unpaid = PlacedOrder { drink: String::from("tea") };
    unpaid.serve();
}
```

```text
error[E0599]: no method named `serve` found for struct `PlacedOrder` in the current scope
  --> src\main.rs:31:12
   |
 1 | struct PlacedOrder {
   | ------------------ method `serve` not found for this struct
...
31 |     unpaid.serve();
   |            ^^^^^ method not found in `PlacedOrder`
```

The unpaid latte can't even be written.

## Comparing the two

| | Trait objects | Types |
|---|---|---|
| wrong step | ignored at run time | compile error |
| one variable for any state | yes | no: each step returns a new type |
| adding a state | add a type | change the methods around it |

The Rust Book's conclusion: the object-oriented version works in Rust, but encoding states as types
uses Rust's strengths and turns invalid steps into compile errors. When states must be stored together
(a list of orders in different states), an enum (lesson 4.3) or the trait-object version fits better.

## Common mistakes

- **A status field checked by hand in every method.** One forgotten check lets a wrong step through.
- **`&mut self` for transitions in the type version.** Take `self`, so the old state can't be used
  again.
- **Expecting the trait-object version to catch wrong steps when compiling.** It can only ignore or
  report them while running.
- **Forgetting `Option::take`.** You can't move the box out of `&mut self` directly; `take()` leaves
  `None` behind while you transform it.

## Going further

- *The Rust Programming Language*, [Implementing an Object-Oriented Design Pattern](https://doc.rust-lang.org/book/ch18-03-oo-design-patterns.html)
- *Standard library*, [`Option::take`](https://doc.rust-lang.org/std/option/enum.Option.html#method.take)

## Recap

- The state pattern gives each state its own behaviour and lets states choose the next one.
- With trait objects: `Box<dyn State>`, transitions take `self: Box<Self>`, wrong steps are handled at
  run time.
- With types: one struct per state, transitions take `self` and return the next type, wrong steps don't
  compile.
- Choose types when steps happen in a fixed order in code; trait objects or enums when states are
  stored and mixed.

**You've finished chapter 17: you can design with traits, patterns and states.** Next, chapter 18
covers Rust's advanced features, starting with advanced traits in lesson 18.1.
