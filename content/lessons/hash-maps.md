---
slug: hash-maps
title: "Hash maps"
topic: collections
kind: concept
summary: "Store values under keys with HashMap: insert and get, count sales with the entry API, who owns the keys, and why the order of entries isn't fixed."
goal: "Create a HashMap, read with get, update with insert and entry().or_insert, explain key ownership, and avoid relying on iteration order."
requires: [vectors, strings, match]
api: ["HashMap", ".get(key)", ".entry(key)"]
tags: [hash-maps, collections, entry, ownership]
related: [vectors, standard-traits, mutex-and-arc]
---
## Why you need it

> **Key idea:** a hash map finds a value by its **key**, not by its position.

The café counts what's left in the display case: 12 croissants, 8 scones. With a vector you'd need
to remember that croissants are at position 0 and scones at 1, or search through every line to find
"Scone". What the till really wants is to ask: *how many scones?*

> **Hash map:** `HashMap<K, V>`, a collection that stores values of type `V` under keys of type `K`,
> and finds a value from its key quickly, without looking at every entry.

## Inserting and reading

> **Key idea:** `insert(key, value)` stores; **`get(&key)`** returns an `Option`.

```rust
// src/main.rs
use std::collections::HashMap;

fn main() {
    let mut stock = HashMap::new();
    stock.insert(String::from("Croissant"), 12);
    stock.insert(String::from("Scone"), 8);

    match stock.get("Scone") {
        Some(count) => println!("Scones left: {count}"),
        None => println!("We don't sell scones"),
    }

    stock.insert(String::from("Scone"), 7);
    println!("After a sale: {:?}", stock.get("Scone"));
    println!("Muffins: {:?}", stock.get("Muffin"));
}
```

```text
Scones left: 8
After a sale: Some(7)
Muffins: None
```

- `HashMap` isn't loaded automatically like `Vec` and `String`, so `use std::collections::HashMap;`
  brings it in (lesson 7.2 explains `use`).
- Rust works out the types from the first `insert`: `HashMap<String, i32>`.
- `get` returns `Some(&value)` or `None`, because the key may not be there. Here `get("Scone")`
  takes a `&str` although the keys are `String`s; that's allowed for lookups.
- `insert` with a key that already exists **replaces** the old value.

`stock["Scone"]` also reads a value, but **panics** if the key is missing, just like `v[i]` on a
vector. Use it only where a missing key would be a bug.

## Counting with entry

> **Key idea:** `entry(key).or_insert(start)` gives you the value, **creating** it if it's missing.

At closing time the till counts how often each item was sold:

```rust
// src/main.rs
use std::collections::HashMap;

fn main() {
    let sales = ["Latte", "Tea", "Latte", "Scone", "Latte"];
    let mut counts = HashMap::new();
    for item in sales {
        let count = counts.entry(item).or_insert(0);
        *count += 1;
    }
    println!("Lattes sold: {}", counts["Latte"]);
    println!("Teas sold: {}", counts["Tea"]);
    for (item, count) in &counts {
        if *count > 2 {
            println!("Best seller: {item}");
        }
    }
}
```

```text
Lattes sold: 3
Teas sold: 1
Best seller: Latte
```

For each sale, `entry(item)` looks up the item. `or_insert(0)` inserts a 0 if the item isn't in the
map yet, and either way returns a **mutable reference** to the count, so `*count += 1` adds one
(the `*` from lesson 5.1). Without `entry`, you'd need a `get`, then an `if`, then an `insert`.
`for (item, count) in &counts` goes through every key and value by reference.

## Entries come in no fixed order

> **Key idea:** a hash map's iteration order is **not** the insertion order, and can **change
> between runs**.

Print every entry with `for (item, count) in &counts` and the lines may come out in a different
order each time you run the program. By default, Rust's `HashMap` uses a **randomly seeded** hashing
algorithm, chosen to resist attacks that feed a program specially chosen keys (the documentation
calls them HashDoS attacks). That's why the example above only prints entries that pass a test, rather
than "the first one".

When order matters, sort the keys first or use a vector; the standard library also has `BTreeMap`,
a map that keeps its keys sorted.

> **You might think:** entries come out in the order they were inserted.
> **Actually:** the order is unspecified and may differ from run to run. Never rely on it.

## Who owns the keys

> **Key idea:** `insert` **moves** owned keys and values into the map.

```rust
// src/main.rs
use std::collections::HashMap;

fn main() {
    let mut stock = HashMap::new();
    let item = String::from("Croissant");
    stock.insert(item, 12);
    println!("{item}");
}
```

```text
error[E0382]: borrow of moved value: `item`
 --> src\main.rs:7:16
  |
5 |     let item = String::from("Croissant");
  |         ---- move occurs because `item` has type `String`, which does not implement the `Copy` trait
6 |     stock.insert(item, 12);
  |                  ---- value moved here
7 |     println!("{item}");
  |                ^^^^ value borrowed here after move
```

The map now owns the `String`: when the map is dropped, so are its keys and values. `Copy` values
like the `12` are simply copied. If a map stores references instead (as the `counts` map above
stores `&str` keys pointing at the `sales` array), the referenced data must live at least as long
as the map; lesson 9.1 explains how Rust checks that.

## Common mistakes

- **Forgetting `use std::collections::HashMap;`.** `HashMap` isn't available without it.
- **`map[key]` with a key that may be missing.** It panics; use `get`.
- **`get` then `insert` to update a count.** `entry(key).or_insert(0)` does it in one step.
- **Relying on iteration order.** Sort first, or use `BTreeMap`.
- **Using a `String` after inserting it.** Insert a clone, or look it up through the map.

## Going further

- *The Rust Programming Language*, [Storing Keys with Associated Values in Hash Maps](https://doc.rust-lang.org/book/ch08-03-hash-maps.html)
- *Standard library*, [`HashMap`](https://doc.rust-lang.org/std/collections/struct.HashMap.html) and
  [`BTreeMap`](https://doc.rust-lang.org/std/collections/struct.BTreeMap.html)

## Recap

- `HashMap<K, V>` stores values under keys; bring it in with `use std::collections::HashMap;`.
- `insert` adds or replaces; `get` returns an `Option`; `map[key]` panics on a missing key.
- `entry(key).or_insert(start)` returns a mutable reference, creating the entry when needed.
- Iteration order is unspecified and can change between runs.
- `insert` moves owned keys and values into the map.

**You now know Rust's three everyday collections.** Next, chapter 6 handles what goes wrong,
starting with panics in lesson 6.1.
