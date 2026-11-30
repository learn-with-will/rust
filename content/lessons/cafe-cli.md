---
slug: cafe-cli
title: "Project: the café command-line tool"
topic: command-line-programs
kind: build
summary: "Track 2 in one tool: a cafe library that reads a menu file and computes bills, a thin binary with menu and bill commands, an error enum, and tests."
goal: "Build a library and thin binary that read a menu file, compute bills with iterators and ?, report every error clearly, and pass unit, integration and doc tests."
requires: [arguments-files-and-exit-codes, custom-error-types, integration-and-doc-tests, iterator-adapters]
api: ["Option::ok_or_else", "Result::map_err", "Box<dyn Error>"]
tags: [project, cli, errors, testing]
related: [cafe-till, workspaces, clap]
---
## What you'll build

> **Key idea:** a real tool, built the way Rust programs are built: **logic in a library**, a **thin
> binary**, and **tests**.

The manager wants to check prices and add up orders from a terminal, using the menu file the café
keeps up to date. Two commands:

```text
$ cafe menu menu.csv
espresso    2.50
latte       3.50
mocha       3.80
croissant   2.80
$ cafe bill menu.csv latte:2 croissant
Total: 9.80 euros
```

(`$` marks what you type; with Cargo, run them as `cargo run -- menu menu.csv` and so on.) And when
something is wrong, the tool says exactly what, on standard error, with exit code 1:

```text
cafe: menu line 4 is not valid: mocha;380
cafe: cocoa is not on the menu
cafe: cannot read missing.csv: The system cannot find the file specified. (os error 2)
```

It uses Track 2 throughout: a library crate and a binary (chapter 7), an error enum with `Display`
(lesson 8.5), iterators and closures (chapter 10), tests of three kinds (chapter 11), files, arguments
and exit codes (lesson 13.1), and no Clippy warnings (lesson 12.3).

## Steps

**Step 1. The package and the menu file**

```bash
cargo new cafe
cd cafe
```

Create `menu.csv` next to `Cargo.toml`. Lines starting with `#` are comments:

```csv
# menu.csv
# Corner Café menu
espresso,250
latte,350
mocha,380
croissant,280
```

**Step 2. The types**

The library starts in `src/lib.rs` with a menu item and one error type for everything that can go
wrong. Deriving `PartialEq` lets tests compare them with `assert_eq!`.

```rust
// src/lib.rs (part 1 of 6)
use std::fmt;

#[derive(Debug, PartialEq)]
pub struct MenuItem {
    pub name: String,
    pub price_cents: u32,
}

#[derive(Debug, PartialEq)]
pub enum CafeError {
    BadLine { number: usize, text: String },
    NotOnMenu(String),
    BadQuantity(String),
}
```

**Step 3. Error messages**

```rust
// src/lib.rs (part 2 of 6)
impl fmt::Display for CafeError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            CafeError::BadLine { number, text } => {
                write!(f, "menu line {number} is not valid: {text}")
            }
            CafeError::NotOnMenu(name) => write!(f, "{name} is not on the menu"),
            CafeError::BadQuantity(line) => write!(f, "bad number of cups in {line}"),
        }
    }
}

impl std::error::Error for CafeError {}
```

As in lesson 8.5: `Display` gives each variant its message, and the empty `impl` makes `CafeError` a
standard error, so `?` can turn it into a `Box<dyn Error>` later.

**Step 4. Reading the menu**

```rust
// src/lib.rs (part 3 of 6)
/// Reads `name,price_in_cents` lines, skipping empty lines and `#` comments.
pub fn parse_menu(text: &str) -> Result<Vec<MenuItem>, CafeError> {
    let mut menu = Vec::new();
    for (index, line) in text.lines().enumerate() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let bad_line = || CafeError::BadLine {
            number: index + 1,
            text: line.to_string(),
        };
        let (name, price) = line.split_once(',').ok_or_else(bad_line)?;
        let price_cents = price.trim().parse().map_err(|_| bad_line())?;
        menu.push(MenuItem {
            name: name.trim().to_string(),
            price_cents,
        });
    }
    Ok(menu)
}
```

- `text.lines().enumerate()` gives each line with its position, so errors can name the line number
  (people count from 1, hence `index + 1`).
- `bad_line` is a **closure** (lesson 10.1) that builds the error for this line; it's used in two places.
- `split_once(',')` returns an `Option`. **`ok_or_else(bad_line)`** turns `None` into `Err(...)`, made by
  calling the closure, so `?` can return it.
- `parse()` returns a `Result` with a `ParseIntError`. **`map_err(|_| bad_line())`** replaces that
  error with ours; then `?` returns it. The price's type, `u32`, comes from the `MenuItem` field.

**Step 5. The bill**

```rust
// src/lib.rs (part 4 of 6)
/// Adds up order lines like `latte:2` (or `latte` for one cup) using the menu's prices.
pub fn bill(menu: &[MenuItem], lines: &[String]) -> Result<u32, CafeError> {
    let mut total = 0;
    for line in lines {
        let (name, cups) = line.split_once(':').unwrap_or((line, "1"));
        let item = menu
            .iter()
            .find(|item| item.name == name)
            .ok_or_else(|| CafeError::NotOnMenu(name.to_string()))?;
        let cups: u32 = cups
            .parse()
            .map_err(|_| CafeError::BadQuantity(line.clone()))?;
        total += item.price_cents * cups;
    }
    Ok(total)
}
```

Each order line looks like `latte:2`, or just `latte` for one cup: `unwrap_or((line, "1"))` supplies
that default when there's no `:`. `menu.iter().find(...)` searches the menu (lesson 10.3), and
`ok_or_else` turns a missing item into `NotOnMenu`.

**Step 6. Prices in euros, with a tested example**

```rust
// src/lib.rs (part 5 of 6)
/// Formats cents as euros.
///
/// ```
/// assert_eq!(cafe::euros(1050), "10.50");
/// ```
pub fn euros(cents: u32) -> String {
    format!("{}.{:02}", cents / 100, cents % 100)
}
```

The example in the documentation comment runs as a doc test (lesson 11.2).

**Step 7. A unit test**

```rust
// src/lib.rs (part 6 of 6)
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reports_the_bad_line_number() {
        let error = parse_menu("latte,350\nmocha,lots").unwrap_err();
        assert_eq!(
            error,
            CafeError::BadLine {
                number: 2,
                text: String::from("mocha,lots")
            }
        );
    }
}
```

This checks the detail that matters most to whoever edits `menu.csv`: the error names the right line.

**Step 8. The thin binary**

`src/main.rs` only connects the library to the command line. First, `main`:

```rust
// src/main.rs (part 1 of 2)
use std::error::Error;
use std::{env, fs, process};

use cafe::{bill, euros, parse_menu};

const USAGE: &str = "usage: cafe menu <file> | cafe bill <file> <item[:cups]>...";

fn main() {
    let args: Vec<String> = env::args().collect();
    if let Err(error) = run(&args) {
        eprintln!("cafe: {error}");
        process::exit(1);
    }
}
```

All the work happens in `run`, which returns a `Result`. `main` prints any error to standard error
with the prefix `cafe:` and exits with code 1. (Returning the `Result` from `main` would also work,
but it prints the `Debug` form of the error, not the friendly message.)

```rust
// src/main.rs (part 2 of 2)
fn run(args: &[String]) -> Result<(), Box<dyn Error>> {
    let (Some(command), Some(path)) = (args.get(1), args.get(2)) else {
        return Err(USAGE.into());
    };
    let text = fs::read_to_string(path).map_err(|error| format!("cannot read {path}: {error}"))?;
    let menu = parse_menu(&text)?;
    match command.as_str() {
        "menu" => {
            for item in &menu {
                println!("{:<9} {:>6}", item.name, euros(item.price_cents));
            }
        }
        "bill" => println!("Total: {} euros", euros(bill(&menu, &args[3..])?)),
        other => return Err(format!("unknown command {other}; {USAGE}").into()),
    }
    Ok(())
}
```

- `let (Some(command), Some(path)) = (...) else { ... };` checks both arguments at once with
  `let ... else` (lesson 4.5). `args.get(1)` returns an `Option`, so a missing argument can't panic.
- `USAGE.into()` and `format!(...).into()` turn text into a `Box<dyn Error>`: the standard library
  implements `From` for that (lesson 8.4).
- `map_err` adds the file name to the operating system's error before `?` returns it.
- `&args[3..]` is a slice of everything after the file name: the order lines (lesson 3.4).

**Step 9. An integration test**

```rust
// tests/bill.rs
use cafe::{CafeError, bill, parse_menu};

fn order(lines: &[&str]) -> Vec<String> {
    lines.iter().map(|line| line.to_string()).collect()
}

#[test]
fn bills_a_breakfast() {
    let menu = parse_menu("latte,350\ncroissant,280").unwrap();
    let total = bill(&menu, &order(&["latte:2", "croissant"])).unwrap();
    assert_eq!(total, 980);
}

#[test]
fn refuses_unknown_items() {
    let menu = parse_menu("latte,350").unwrap();
    let error = bill(&menu, &order(&["cocoa:1"])).unwrap_err();
    assert_eq!(error, CafeError::NotOnMenu(String::from("cocoa")));
}
```

The test uses only the library's public items, like any outside user (lesson 11.2). The small helper
`order` turns string literals into the `Vec<String>` that `bill` takes, as the command line provides.

## Check your work

Run the two commands from the top of this lesson, then every mistake:

| You run | You see |
|---|---|
| `cargo run -- bill menu.csv cocoa` | `cafe: cocoa is not on the menu` |
| `cargo run -- bill menu.csv latte:two` | `cafe: bad number of cups in latte:two` |
| `cargo run -- bill missing.csv latte` | `cafe: cannot read missing.csv: ...` |
| `cargo run -- order menu.csv` | `cafe: unknown command order; usage: ...` |
| `cargo run` | `cafe: usage: cafe menu <file> ...` |

Each ends with exit code 1. To see the menu error, change `mocha,380` to `mocha;380` and run
`cargo run -- menu menu.csv`: `cafe: menu line 4 is not valid: mocha;380`. It's line 4 of the file,
because the comment is line 1: the numbers count every line, as an editor shows them.

Then run the tests:

```bash
cargo test
```

The end of the output:

```text
     Running tests\bill.rs (target\debug\build\cafe/309249ab008ccef1\out\bill-309249ab008ccef1.exe)

running 2 tests
test bills_a_breakfast ... ok
test refuses_unknown_items ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests cafe

running 1 test
test src\lib.rs - euros (line 71) ... ok
```

Above it, the unit test `tests::reports_the_bad_line_number` passes too. Finally, `cargo clippy
--all-targets` (which also checks the tests) should print no warnings, and `cargo fmt --check` nothing.

## Recap

- The library (`src/lib.rs`) holds the menu parsing, the bill and the error type; the binary only
  handles arguments, files, output and exit codes.
- `ok_or_else` turns an `Option` into a `Result`, and `map_err` replaces an error, so `?` works with your
  own error type.
- A `run` function returning `Result<(), Box<dyn Error>>` keeps `main` to "print the error, exit 1".
- Unit, integration and doc tests each check the library from a different side.
- Errors are specific: which line, which item, which file.

**You've finished Track 2: the café's code is now a tested library with a real command-line tool.**
Next, Track 3 starts with smart pointers, in lesson 14.1.
