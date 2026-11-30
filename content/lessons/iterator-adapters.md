---
slug: iterator-adapters
title: "Iterator adapters"
topic: closures-and-iterators
kind: task
summary: "Answer the café's end-of-day questions with iterator chains: map, filter and sum, enumerate, rev and take, zip, fold, collect into a HashMap, any, all and find."
goal: "Combine iterator adapters and consumers to total, filter, number, pair, group and search a list of sales, and know that chains cost no more than loops."
requires: [iterators, closures, hash-maps]
api: [".map().filter()", ".zip() / .enumerate()", ".fold()"]
tags: [iterators, adapters, closures, functional]
related: [iterators, closures, cafe-cli]
---
## Why you need it

> **Key idea:** most loops that **total**, **filter** or **search** are clearer as an iterator chain.

At closing time the manager asks the till a list of questions. How much did we take? How many lattes
did we sell? What were the last three sales? Which hour was busiest? Did anyone order tea? Each answer
is a loop with a counter, an `if` and maybe a temporary vector. With iterator adapters, each is one
chain you can read from left to right.

## Try it

**Step 1. The day's sales.** In a new package `cafe`, put the data in the library, so each step's
`main.rs` can use it:

```rust
// src/lib.rs
pub struct Sale {
    pub drink: &'static str,
    pub cups: u32,
    pub cents: u32,
    pub hour: u32,
}

pub fn todays_sales() -> Vec<Sale> {
    vec![
        Sale { drink: "latte", cups: 2, cents: 700, hour: 8 },
        Sale { drink: "tea", cups: 1, cents: 220, hour: 8 },
        Sale { drink: "latte", cups: 1, cents: 350, hour: 12 },
        Sale { drink: "mocha", cups: 3, cents: 1140, hour: 12 },
        Sale { drink: "espresso", cups: 1, cents: 250, hour: 12 },
        Sale { drink: "latte", cups: 2, cents: 700, hour: 16 },
    ]
}
```

`&'static str` fits here: the drink names are string literals (lesson 9.2).

**Step 2. Totals with map, filter and sum.**

```rust
// src/main.rs
use cafe::todays_sales;

fn main() {
    let sales = todays_sales();
    let takings: u32 = sales.iter().map(|sale| sale.cents).sum();
    let lattes: u32 = sales
        .iter()
        .filter(|sale| sale.drink == "latte")
        .map(|sale| sale.cups)
        .sum();
    println!("Takings: {takings} cents, lattes: {lattes} cups");
}
```

```text
Takings: 3360 cents, lattes: 5 cups
```

Read the second chain top to bottom: all sales, keep the lattes, turn each into its number of cups,
add them up. Long chains are written one call per line.

**Step 3. Numbering, reversing and limiting.**

```rust
// src/main.rs
use cafe::todays_sales;

fn main() {
    let sales = todays_sales();
    for (index, sale) in sales.iter().enumerate().rev().take(3) {
        println!("#{} {} x {}", index + 1, sale.cups, sale.drink);
    }
}
```

```text
#6 2 x latte
#5 1 x espresso
#4 3 x mocha
```

`enumerate` pairs each item with its position, starting at 0, as a tuple you can destructure.
`rev` goes backwards, and `take(3)` stops after three items. Order matters: the numbers were added
before reversing, so they still match the original positions.

**Step 4. Pairing two lists with zip, into a HashMap.**

```rust
// src/main.rs
use std::collections::HashMap;

fn main() {
    let names = ["espresso", "latte", "mocha", "tea"];
    let prices = [250, 350, 380, 220];
    let menu: HashMap<&str, u32> = names.into_iter().zip(prices).collect();
    println!("A mocha costs {} cents", menu["mocha"]);
    let pairs: Vec<(&str, u32)> = names.into_iter().zip(prices).take(2).collect();
    println!("{pairs:?}");
}
```

```text
A mocha costs 380 cents
[("espresso", 250), ("latte", 350)]
```

`zip` walks two iterators side by side and yields pairs; it stops at the shorter one. `collect` builds
whatever the type on the left asks for: a `HashMap` from `(key, value)` pairs, or a `Vec` of tuples.
This replaces lesson 2.6's two arrays "kept in step by position".

**Step 5. Grouping with fold.**

```rust
// src/main.rs
use cafe::todays_sales;
use std::collections::HashMap;

fn main() {
    let sales = todays_sales();
    let cups_per_hour = sales.iter().fold(HashMap::new(), |mut map, sale| {
        *map.entry(sale.hour).or_insert(0) += sale.cups;
        map
    });
    let (hour, cups) = cups_per_hour.iter().max_by_key(|(_, cups)| **cups).unwrap();
    println!("Busiest: {hour}:00 with {cups} cups");
}
```

```text
Busiest: 12:00 with 5 cups
```

`fold` carries a value through the whole iteration: it starts with an empty map, and the closure
receives the map so far plus one sale, and returns the updated map. `max_by_key` returns the item with
the largest key, as an `Option` (an empty map has no maximum). Here the map isn't empty, so `unwrap` is
safe.

**Step 6. Questions with any, all and find.**

```rust
// src/main.rs
use cafe::todays_sales;

fn main() {
    let sales = todays_sales();
    let any_tea = sales.iter().any(|sale| sale.drink == "tea");
    let all_small = sales.iter().all(|sale| sale.cups <= 3);
    let first_lunch = sales.iter().find(|sale| sale.hour >= 12);
    println!("Tea sold: {any_tea}, all orders 3 cups or fewer: {all_small}");
    if let Some(sale) = first_lunch {
        println!("First sale after noon: {}", sale.drink);
    }
}
```

```text
Tea sold: true, all orders 3 cups or fewer: true
First sale after noon: latte
```

`any` and `all` stop as soon as the answer is known; `find` returns the first matching item as an
`Option`.

## Loops or iterators?

> **Key idea:** iterator chains are a **zero-cost abstraction**: no slower than the loop you'd write.

Because adapters are lazy and get compiled into a single pass, a chain doesn't build temporary lists.
The Rust Book compares a loop and an iterator version of the same search and finds them similar in
speed; it explains that iterators compile down to roughly the same code as a hand-written loop, and
calls them one of Rust's zero-cost abstractions. So choose by readability: a chain for "transform,
keep, combine"; a plain `for` loop when each step does several unrelated things or prints as it goes.

## Common mistakes

- **Forgetting the consumer.** A chain ending in `map` or `filter` does nothing (lesson 10.2).
- **Reversing after `enumerate` when you wanted new numbers.** Call `enumerate` after `rev` to number
  from the end.
- **`**` puzzles in closures.** Adapters like `filter` pass a reference to each item; when items are
  references too, you get `&&T`. Patterns like `|(_, cups)| **cups` follow the same logic.
- **`unwrap` on `max`, `min` or `find` of something that might be empty.** Handle the `None`.

## Going further

- *The Rust Programming Language*, [Processing a Series of Items with Iterators](https://doc.rust-lang.org/book/ch13-02-iterators.html)
  and [Performance in Loops vs. Iterators](https://doc.rust-lang.org/book/ch13-04-performance.html)
- *Standard library*, [`Iterator`](https://doc.rust-lang.org/std/iter/trait.Iterator.html): every
  adapter and consumer, with examples
- *Rust by Example*, [Iterator::any](https://doc.rust-lang.org/rust-by-example/fn/closures/closure_examples/iter_any.html)
  and [Iterator::find](https://doc.rust-lang.org/rust-by-example/fn/closures/closure_examples/iter_find.html)

## Recap

- `map` transforms, `filter` keeps, `sum`/`count`/`collect` finish a chain.
- `enumerate` adds positions, `rev` reverses, `take(n)` limits, `zip` pairs two iterators.
- `fold` carries a value (like a map of counts) through the whole iteration.
- `any`, `all` and `find` answer yes/no and "which one" questions, stopping early.
- Chains compile to code as fast as hand-written loops; choose by readability.

**You've finished chapter 10: the till's calculations can now be short and clear.** Next, chapter 11
makes sure they stay correct: tests.
