---
slug: integration-and-doc-tests
title: "Integration and documentation tests"
topic: testing
kind: task
summary: "Test the café library from the outside with the tests folder, keep main.rs thin so everything is testable, and write documentation examples that cargo test runs."
goal: "Write an integration test in tests/, explain why logic belongs in lib.rs, document a function with /// and an example, and run doc tests and cargo doc."
requires: [unit-tests, packages-and-crates]
api: ["tests/*.rs", "/// # Examples", "cargo doc --open"]
tags: [testing, integration-tests, doc-tests, documentation]
related: [unit-tests, cafe-cli, workspaces]
---
## Why you need it

> **Key idea:** **integration tests** use the library exactly the way other code will: from outside,
> through its public items only.

Unit tests (lesson 11.1) live inside the library and can test private details. That's useful, but it
doesn't prove the library works as a whole for its users: the command-line tool, the web server. And
the comments that explain each function slowly go stale as the code changes. Rust has an answer for
both: tests in a separate `tests` folder, and examples in documentation that are run as tests.

## Try it

**Step 1. A documented library.** In the `cafe` package, write `src/lib.rs` with a documentation
comment on `total_cents`:

```rust
// src/lib.rs
/// Adds up the prices of an order, in cents.
///
/// # Examples
///
/// ```
/// let total = cafe::total_cents(&[350, 280]);
/// assert_eq!(total, 630);
/// ```
pub fn total_cents(prices: &[u32]) -> u32 {
    prices.iter().sum()
}

/// Splits a bill evenly. Leftover cents (from integer division) are dropped.
///
/// # Panics
///
/// Panics if `people` is 0.
pub fn split_bill(total_cents: u32, people: u32) -> u32 {
    if people == 0 {
        panic!("cannot split a bill between 0 people");
    }
    total_cents / people
}
```

> **Documentation comment:** a comment starting with `///`, written above an item. It's written in
> Markdown, and `cargo doc` turns it into web pages.

The headings `# Examples` and `# Panics` are conventions the standard library uses too. The code
inside the example is not just text: it's a test.

**Step 2. An integration test.** Create a folder `tests` next to `src`, and a file in it:

```rust
// tests/bill.rs
use cafe::{split_bill, total_cents};

#[test]
fn a_shared_breakfast() {
    let total = total_cents(&[350, 280, 340]);
    assert_eq!(split_bill(total, 2), 485);
}
```

Each file in `tests` is compiled as its own crate that uses the library by name, like any outside
user. So it can only reach `pub` items, and it needs no `#[cfg(test)]`: Cargo only builds this folder
for `cargo test`.

**Step 3. Run everything.**

```bash
cargo test
```

```text
     Running unittests src\lib.rs (target\debug\build\cafe/e0ff04f90d68f12c\out\cafe-e0ff04f90d68f12c.exe)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running tests\bill.rs (target\debug\build\cafe/309249ab008ccef1\out\bill-309249ab008ccef1.exe)

running 1 test
test a_shared_breakfast ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests cafe

running 1 test
test src\lib.rs - total_cents (line 5) ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

all doctests ran in 0.78s; merged doctests compilation took 0.20s
```

Three sections: unit tests in the library (none in this file), the integration test file `bill.rs`,
and the doc tests, named after the item and the line where the example starts. `cargo test --test
bill` runs only that integration test file; `cargo test --doc` only the doc tests.

**Step 4. Read the documentation.**

```bash
cargo doc --open
```

This builds HTML documentation for your crate and its dependencies, and opens it in your browser: the
same layout as docs.rs (lesson 7.4) and the standard library's documentation.

## Why main.rs stays thin

> **Key idea:** only a **library** can be tested from outside, so the logic belongs in `lib.rs`.

The `tests` folder can only use a library crate; a binary in `src/main.rs` offers nothing to import.
That's the practical reason for lesson 7.1's split: `src/lib.rs` holds the café's logic, fully
testable, and `src/main.rs` only connects it to the keyboard and the screen:

```rust
// src/main.rs
fn main() {
    let total = cafe::total_cents(&[350, 280, 340]);
    println!("Total {total} cents, {} each for two", cafe::split_bill(total, 2));
}
```

```text
Total 970 cents, 485 each for two
```

What's left in `main.rs` is so small that a quick run checks it.

## Documentation that can't go stale

> **Key idea:** because examples are **compiled and run**, an outdated example fails the tests.

If someone renames `total_cents` and forgets the comment, the doc test stops compiling and `cargo test`
fails. Examples in documentation stay correct for the same reason the rest of the code does. Write one
for each public function: it shows how to use it and checks that it works.

| Kind | Lives in | Can test |
|---|---|---|
| unit test | `#[cfg(test)]` module in `src` | private and public items |
| integration test | `tests/*.rs` | public items only |
| doc test | `///` examples | public items only |

## Common mistakes

- **Putting logic in `main.rs`.** It can't be tested from `tests/`; move it to `lib.rs`.
- **Adding `#[cfg(test)]` in `tests/` files.** Not needed: the folder is only built for testing.
- **Using a private function in an integration test.** Only `pub` items are reachable from outside.
- **Doc examples that don't use the crate's name.** Each doc test is its own little program; refer to
  items as `cafe::total_cents`.

## Going further

- *The Rust Programming Language*, [Test Organization](https://doc.rust-lang.org/book/ch11-03-test-organization.html)
  and [Making Useful Documentation Comments](https://doc.rust-lang.org/book/ch14-02-publishing-to-crates-io.html#making-useful-documentation-comments)
- *The rustdoc book*, [Documentation tests](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html)

## Recap

- Files in `tests/` are integration tests: separate crates that use only the library's public items.
- `///` comments document items in Markdown; their code examples run as doc tests.
- `cargo test` runs unit, integration and doc tests; `--test name` and `--doc` pick one kind.
- `cargo doc --open` builds and opens the documentation.
- Keep `main.rs` thin and the logic in `lib.rs`, where all three kinds of tests can reach it.

**You've finished chapter 11: the till's logic can now be tested from every side.** Next, chapter 12
looks at the rest of the toolchain, starting with release profiles in lesson 12.1.
