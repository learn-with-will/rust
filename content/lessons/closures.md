---
slug: closures
title: "Closures"
topic: closures-and-iterators
kind: concept
summary: "Functions without a name that capture their surroundings: closure syntax, capturing by reference or with move, and the Fn, FnMut and FnOnce traits."
goal: "Write closures, pass them to sort_by_key and your own functions, explain how they capture variables, use move, and choose between Fn, FnMut and FnOnce."
requires: [trait-bounds, ownership, vectors]
api: ["|x| x + 1", "move", "impl Fn(u32) -> u32"]
tags: [closures, functions, capture, fn-traits]
related: [iterators, iterator-adapters, threads]
---
## Why you need it

> **Key idea:** a **closure** is a small function you write right where you need it, and it can use
> the variables around it.

The till lists today's orders, and the manager wants them sorted: by total, then by customer, then by
time. The vector has a `sort_by_key` method that can sort by anything, but it needs to be told *what*
to sort by, and that "what" is a piece of code. Writing a named function for each choice, far away
from where it's used, is clumsy.

> **Closure:** an anonymous function, written `|parameters| body`, that can be stored in a variable or
> passed to another function, and that can use (**capture**) variables from where it was written.

## Writing closures

> **Key idea:** `|order| order.total_cents` is a whole function: **parameters** between bars, then the
> **body**.

```rust
// src/main.rs
struct Order {
    customer: String,
    total_cents: u32,
}

fn main() {
    let mut orders = vec![
        Order { customer: String::from("Ana"), total_cents: 630 },
        Order { customer: String::from("Ben"), total_cents: 350 },
        Order { customer: String::from("Chloé"), total_cents: 920 },
    ];
    orders.sort_by_key(|order| order.total_cents);
    for order in &orders {
        println!("{:<6} {}", order.customer, order.total_cents);
    }

    let add_milk = |price: u32| price + 50;
    println!("Latte with milk: {}", add_milk(300));
}
```

```text
Ben    350
Ana    630
Chloé  920
Latte with milk: 350
```

`sort_by_key` calls the closure for each order and sorts by what it returns. `add_milk` is a closure
stored in a variable and called like a function. Types can usually be left out: Rust infers them from
how the closure is used. A body with several statements goes in braces: `|price| { let p = price + 50; p }`.

## Capturing the surroundings

> **Key idea:** a closure **borrows** the variables it uses, or **moves** them in, and the borrowing
> rules still apply.

```rust
// src/main.rs
fn main() {
    let shop = String::from("Corner Café");
    let print_header = || println!("--- {shop} ---");
    print_header();
    print_header();

    let mut cups = 0;
    let mut add_cup = || cups += 1;
    add_cup();
    add_cup();
    println!("{shop}: {cups} cups");
}
```

```text
--- Corner Café ---
--- Corner Café ---
Corner Café: 2 cups
```

A normal function can't see `shop` or `cups`; a closure can. Rust picks the lightest way to capture
each variable:

- `print_header` only **reads** `shop`, so it captures a shared reference (`&shop`). `shop` is still
  usable afterwards.
- `add_cup` **changes** `cups`, so it captures a mutable reference. That's why `add_cup` itself must be
  `let mut`, and why `cups` can't be read until `add_cup` is last used (lesson 3.3).

## move closures

> **Key idea:** **`move`** makes the closure **take ownership** of what it captures.

A closure that outlives the function that made it can't borrow that function's variables. Here a
function builds a pricing rule with a discount:

```rust
// src/main.rs
fn member_price(discount: u32) -> impl Fn(u32) -> u32 {
    |price| price - discount
}

fn main() {
    let rule = member_price(30);
    println!("{}", rule(350));
}
```

```text
error[E0373]: closure may outlive the current function, but it borrows `discount`, which is owned by the current function
 --> src\main.rs:2:5
  |
2 |     |price| price - discount
  |     ^^^^^^^         -------- `discount` is borrowed here
  |     |
  |     may outlive borrowed value `discount`
```

`discount` ends with `member_price`, but the closure lives on in `rule`. Writing `move |price| price -
discount` copies `discount` into the closure (a `u32` is `Copy`; a `String` would be moved), and the
program prints `320`. You'll need `move` again for threads (lesson 15.1).

## Fn, FnMut and FnOnce

> **Key idea:** three traits say what a closure **does** with its captures, and how often it can be
> called.

| Trait | The closure | Can be called |
|---|---|---|
| `Fn` | only reads what it captured | any number of times |
| `FnMut` | changes what it captured | many times, through `mut` |
| `FnOnce` | moves something out of itself | once |

Every closure implements the traits that fit what its body does. A function that accepts a closure
says which one it needs, as a trait bound (lesson 8.3), like `-> impl Fn(u32) -> u32` above:

```rust
// src/main.rs
fn apply(price: u32, rule: impl Fn(u32) -> u32) -> u32 {
    rule(price)
}

fn main() {
    let happy_hour = 20;
    println!("{}", apply(350, |p| p - happy_hour));
    println!("{}", apply(350, |p| p * 2));
}
```

```text
330
700
```

A closure that gives away something it owns can only run once:

```rust
// src/main.rs
fn main() {
    let order = String::from("latte");
    let serve = move || order;
    let first = serve();
    let second = serve();
    println!("{first} {second}");
}
```

```text
error[E0382]: use of moved value: `serve`
 --> src\main.rs:5:18
  |
4 |     let first = serve();
  |                 ------- `serve` moved due to this call
5 |     let second = serve();
  |                  ^^^^^ value used here after move
  |
note: closure cannot be invoked more than once because it moves the variable `order` out of its environment
```

The first call hands the `String` to `first`; there's nothing left for a second call. Functions that
call a closure only once, such as `Option::unwrap_or_else`, ask for `FnOnce`, the most accepting bound.

## Common mistakes

- **Expecting a closure to work with several types.** Its parameter types are fixed by its first use;
  calling it later with another type is a mismatched-types error.
- **Forgetting `let mut` for a closure that changes captures.** A closure that changes state is
  `FnMut` and must be stored in a `mut` variable to be called.
- **Returning a closure that borrows a local.** Add `move` (error E0373).
- **Using a captured variable while a closure still borrows it mutably.** Finish with the closure
  first.

## Going further

- *The Rust Programming Language*, [Closures](https://doc.rust-lang.org/book/ch13-01-closures.html)
- *The Rust Reference*, [Closure expressions](https://doc.rust-lang.org/reference/expressions/closure-expr.html)
- *Standard library*, [`Fn`](https://doc.rust-lang.org/std/ops/trait.Fn.html),
  [`FnMut`](https://doc.rust-lang.org/std/ops/trait.FnMut.html) and
  [`FnOnce`](https://doc.rust-lang.org/std/ops/trait.FnOnce.html)

## Recap

- `|params| body` is a closure: an anonymous function you can store or pass around.
- Closures capture variables from where they are written, by reference by default.
- `move` makes a closure take ownership of its captures; it's needed when the closure outlives them.
- `Fn` reads, `FnMut` changes, `FnOnce` consumes; functions name the one they need as a bound.
- Types are inferred from the closure's use and stay fixed after it.

**You now know how to write and pass around closures.** Next, lesson 10.2 meets the things closures
are used with most: iterators.
