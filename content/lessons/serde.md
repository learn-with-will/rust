---
slug: serde
title: "Serde"
topic: popular-crates
kind: task
summary: "Turn Rust values into JSON and back with Serde: derive Serialize and Deserialize, write and read the café's menu as JSON, rename fields, and read the errors."
goal: "Add serde and serde_json, derive Serialize and Deserialize, convert a menu to JSON and back, rename a field, and handle bad JSON as an error."
requires: [dependencies, standard-traits, custom-error-types]
api: ["#[derive(Serialize)]", "serde_json::to_string_pretty", "serde_json::from_str"]
tags: [serde, json, crates, serialization]
related: [dependencies, macros, cafe-cli]
---
## Why you need it

> **Key idea:** **Serde** converts Rust values to and from formats like JSON, with one `derive`.

The café's website wants the menu as JSON, and the manager would rather edit a JSON file than the
comma-separated one from lesson 13.2, which broke on names with commas. Writing a JSON parser by hand
would take days and miss cases. Serde ("**ser**ialize/**de**serialize") is the crate nearly every Rust
program uses for this.

> **Serialization:** turning a value into a format that can be stored or sent, such as JSON text.
> **Deserialization** is the way back.

Serde itself is format-independent: it describes **how** to take a value apart. Separate crates do each
format; `serde_json` does JSON.

## Try it

**Step 1. Add the crates.** The `derive` feature (lesson 7.4) switches on Serde's derive macros:

```bash
cargo add serde --features derive
cargo add serde_json
```

```toml
# Cargo.toml
[package]
name = "cafe"
version = "0.1.0"
edition = "2024"

[dependencies]
serde = { version = "1.0.229", features = ["derive"] }
serde_json = "1.0.154"
```

**Step 2. Derive and convert.**

```rust
// src/main.rs
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
struct MenuItem {
    name: String,
    #[serde(rename = "price")]
    price_cents: u32,
}

fn main() -> Result<(), serde_json::Error> {
    let menu = vec![
        MenuItem { name: String::from("latte"), price_cents: 350 },
        MenuItem { name: String::from("tea"), price_cents: 220 },
    ];
    let json = serde_json::to_string_pretty(&menu)?;
    println!("{json}");
    let back: Vec<MenuItem> = serde_json::from_str(&json)?;
    println!("{back:?}");
    Ok(())
}
```

```text
[
  {
    "name": "latte",
    "price": 350
  },
  {
    "name": "tea",
    "price": 220
  }
]
[MenuItem { name: "latte", price_cents: 350 }, MenuItem { name: "tea", price_cents: 220 }]
```

- `#[derive(Serialize, Deserialize)]` are derive macros (lesson 18.3): they write the conversion code
  for the struct's fields.
- `Vec<MenuItem>` works too: Serde already knows vectors, strings, numbers, `Option`, `HashMap` and
  more, and combines them.
- `#[serde(rename = "price")]` uses a different name in JSON than in Rust, so the website gets `price`
  while the code keeps the clearer `price_cents`.
- `to_string_pretty` writes indented JSON (`to_string` writes it on one line); `from_str` parses it. The
  type to parse into comes from the variable's type, as with `parse` (lesson 2.6).

**Step 3. Bad JSON is an error, not a crash.**

```rust
// src/main.rs
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
struct MenuItem {
    name: String,
    #[serde(rename = "price")]
    price_cents: u32,
}

fn main() {
    let missing: Result<MenuItem, _> = serde_json::from_str(r#"{"name": "mocha"}"#);
    println!("{}", missing.unwrap_err());
    let wrong: Result<MenuItem, _> = serde_json::from_str(r#"{"name": "mocha", "price": "cheap"}"#);
    println!("{}", wrong.unwrap_err());
}
```

```text
missing field `price` at line 1 column 17
invalid type: string "cheap", expected u32 at line 1 column 34
```

`from_str` returns a `Result`; the error says what was wrong and where. `r#"..."#` is a **raw string**:
the quotes inside don't need escaping. A field of type `Option<u32>` would accept a missing `price` as
`None` instead of failing.

**Step 4. Read a file.** Put the JSON from step 2 in `menu.json` next to `Cargo.toml`, and read it the
way lesson 13.1 read a text file:

```json
// menu.json
[
  { "name": "latte", "price": 350 },
  { "name": "flat white, large", "price": 420 }
]
```

```rust
// src/main.rs
use serde::Deserialize;
use std::error::Error;
use std::fs;

#[derive(Deserialize)]
struct MenuItem {
    name: String,
    #[serde(rename = "price")]
    price_cents: u32,
}

fn main() -> Result<(), Box<dyn Error>> {
    let text = fs::read_to_string("menu.json")?;
    let menu: Vec<MenuItem> = serde_json::from_str(&text)?;
    for item in &menu {
        println!("{:<18} {:>4}", item.name, item.price_cents);
    }
    Ok(())
}
```

```text
latte               350
flat white, large   420
```

A name with a comma in it, which broke the CSV menu, is no problem in JSON. Both `?`s convert their
errors into `Box<dyn Error>` (lesson 8.5): file errors and JSON errors alike.

## Common mistakes

- **Forgetting the `derive` feature.** Without `features = ["derive"]`, `#[derive(Serialize)]` isn't
  found.
- **A field that doesn't exist in the JSON.** Deserializing fails with "missing field"; make it an
  `Option` if it's optional.
- **Unwrapping `from_str` on data from outside.** Files and requests can contain anything; handle the
  `Err`.
- **Renaming in Rust and forgetting the JSON.** `#[serde(rename = "...")]` keeps both names stable.

## Going further

- [serde.rs](https://serde.rs/): the official guide, including [attributes](https://serde.rs/attributes.html)
- docs.rs: [`serde_json`](https://docs.rs/serde_json/1.0.154/serde_json/)

## Recap

- Serde describes conversions; format crates like `serde_json` do the actual reading and writing.
- `#[derive(Serialize, Deserialize)]` (with the `derive` feature) writes the conversion code.
- `to_string_pretty` produces JSON; `from_str` parses it into the type you ask for.
- Parsing returns a `Result` whose error names the problem and its line and column.
- `#[serde(rename = "...")]` decouples JSON names from Rust names.

**You now know how to read and write JSON in Rust.** Next, lesson 19.2 rebuilds the café's command-line
tool with Clap.
