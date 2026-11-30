---
slug: unit-tests
title: "Unit tests"
topic: testing
kind: task
summary: "Write unit tests for the café library: #[test] functions in a #[cfg(test)] module, assert macros, failing tests, should_panic, and choosing which tests run."
goal: "Write tests with #[test], assert_eq! and should_panic, read a failing test's output, and run some tests by name, with output, or ignored ones."
requires: [packages-and-crates, modules-and-privacy, panics]
api: ["#[test]", "assert_eq!", "cargo test"]
tags: [testing, unit-tests, assert, cargo-test]
related: [integration-and-doc-tests, panics, cafe-cli]
---
## Why you need it

> **Key idea:** a **test** is code that checks your code, and Cargo runs all of them with one command.

The till's library computes totals and splits bills. When someone changes it next month, how do they
know the totals are still right? Trying it by hand at the keyboard is slow, and nobody tries every
case every time. A test writes the check down once; `cargo test` repeats every check in seconds,
after every change.

> **Unit test:** a small function that runs one piece of code (a unit) with known input and checks
> the result. In Rust, a function marked `#[test]`.

## Try it

**Step 1. Some code to test.** In a library package `cafe` (lesson 7.1), put this in `src/lib.rs`:

```rust
// src/lib.rs
pub fn total_cents(prices: &[u32]) -> u32 {
    prices.iter().sum()
}

pub fn split_bill(total_cents: u32, people: u32) -> u32 {
    if people == 0 {
        panic!("cannot split a bill between 0 people");
    }
    total_cents / people
}
```

**Step 2. The tests.** Add a test module at the bottom of the same file:

```rust
// src/lib.rs (continued)
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn adds_all_prices() {
        assert_eq!(total_cents(&[350, 280]), 630);
    }

    #[test]
    fn empty_order_costs_nothing() {
        assert_eq!(total_cents(&[]), 0);
    }

    #[test]
    #[should_panic(expected = "0 people")]
    fn refuses_zero_people() {
        split_bill(630, 0);
    }
}
```

- **`#[cfg(test)]`** compiles the module only for `cargo test`, so tests never end up in the real
  program.
- **`use super::*;`** brings everything from the parent module (the library) into the tests, private
  functions included: unit tests may test private code.
- **`#[test]`** marks a function as a test. It passes if it returns normally and fails if it panics.
- **`assert_eq!(a, b)`** panics if `a` and `b` differ; `assert!(condition)` panics if the condition is
  false.
- **`#[should_panic(expected = "...")]`** turns it around: the test passes only if the code panics
  with a message containing that text.

**Step 3. Run them.**

```bash
cargo test
```

```text
   Compiling cafe v0.1.0 (C:\Users\you\projects\cafe)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.40s
     Running unittests src\lib.rs (target\debug\build\cafe/e0ff04f90d68f12c\out\cafe-e0ff04f90d68f12c.exe)

running 3 tests
test tests::adds_all_prices ... ok
test tests::empty_order_costs_nothing ... ok
test tests::refuses_zero_people - should panic ... ok

test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests cafe

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Cargo builds a special test program and runs every `#[test]`. Its path contains a code that
identifies the build; yours will differ (and on macOS and Linux it has no `.exe`). The tests run at the same time on several threads, so their order in the output can vary.
"Doc-tests" are tests in documentation comments, empty for now (lesson 11.2).

**Step 4. Watch one fail.** Add a second test module with a test that expects the wrong answer:

```rust
// src/lib.rs (continued)
#[cfg(test)]
mod split_tests {
    use super::*;

    #[test]
    fn split_is_fair() {
        assert_eq!(split_bill(630, 4), 158, "4 people share 630 cents");
    }
}
```

```bash
cargo test split
```

```text
running 1 test
test split_tests::split_is_fair ... FAILED

failures:

---- split_tests::split_is_fair stdout ----

thread 'split_tests::split_is_fair' (5116) panicked at src\lib.rs:39:9:
assertion `left == right` failed: 4 people share 630 cents
  left: 157
 right: 158
```

`cargo test split` runs only the tests whose name contains `split`. The report shows the test's name,
the place, your message, and both values: `left` is the first argument (what the code returned),
`right` the second (what the test expected). 630 / 4 is 157.5, and integer division drops the half
cent (lesson 2.2). Here the test is wrong, not the code; change `158` to `157` and it passes.

## Tests that return Result

> **Key idea:** a test can return **`Result`**, and use `?` instead of `unwrap`.

```rust
// src/lib.rs (continued)
#[cfg(test)]
mod parse_tests {
    #[test]
    fn reads_a_quantity() -> Result<(), std::num::ParseIntError> {
        let cups: u32 = "3".parse()?;
        assert_eq!(cups, 3);
        Ok(())
    }
}
```

The test fails if it returns an `Err`. This keeps tests short when several steps can fail.

## Choosing what runs

| Command | Runs |
|---|---|
| `cargo test` | every test |
| `cargo test split` | tests whose name contains `split` |
| `cargo test -- --show-output` | every test, printing their `println!` output too |
| `cargo test -- --ignored` | only tests marked `#[ignore]` |
| `cargo test -- --test-threads=1` | one test at a time |

Arguments before `--` go to Cargo; after it, to the test program. By default the output of passing
tests is hidden, so a test's `println!` only shows when it fails or with `--show-output`. A slow test
can be marked `#[ignore]` (under its `#[test]`), so it only runs when asked for.

## Common mistakes

- **Forgetting `use super::*;`.** The test module is a child module; without it, the functions aren't
  in scope (lesson 7.2).
- **Mixing up left and right.** `assert_eq!(actual, expected)` reads best; the message shows both
  values either way.
- **Tests that depend on each other.** They run in parallel and in any order; each test must set up
  what it needs.
- **`#[should_panic]` without `expected`.** It then passes on *any* panic, including the wrong one.

## Going further

- *The Rust Programming Language*, [How to Write Tests](https://doc.rust-lang.org/book/ch11-01-writing-tests.html)
  and [Controlling How Tests Are Run](https://doc.rust-lang.org/book/ch11-02-running-tests.html)
- *The Cargo Book*, [`cargo test`](https://doc.rust-lang.org/cargo/commands/cargo-test.html)

## Recap

- A `#[test]` function passes if it returns and fails if it panics (or returns `Err`).
- Unit tests live in a `#[cfg(test)] mod tests` next to the code, with `use super::*;`.
- `assert_eq!`, `assert!` and `#[should_panic(expected = "...")]` express the checks.
- A failing `assert_eq!` shows `left`, `right` and your message.
- `cargo test name` filters; `-- --show-output`, `-- --ignored` and `-- --test-threads=1` change how
  tests run.

**You now know how to write and run unit tests.** Next, lesson 11.2 tests the library from the outside
and turns documentation examples into tests.
