---
slug: arguments-files-and-exit-codes
title: "Arguments, files and exit codes"
topic: command-line-programs
kind: task
summary: "Talk to the outside world from a command-line program: arguments with env::args, files with fs::read_to_string, environment variables, stderr and exit codes."
goal: "Read command-line arguments and a file, check an environment variable, write errors to standard error with eprintln!, and end with a chosen exit code."
requires: [result-and-question-mark, vectors, strings]
api: ["std::env::args", "fs::read_to_string", "process::exit"]
tags: [cli, files, arguments, stderr, exit-codes]
related: [cafe-cli, result-and-question-mark, clap]
---
## Why you need it

> **Key idea:** a command-line program gets its input from **arguments**, **files** and the
> **environment**, and reports back through **output** and an **exit code**.

The manager wants a small tool: `cafe menu.csv` prints the menu from a file, so prices can change
without recompiling anything. That needs four things this course hasn't used yet: the words typed
after the program's name, the contents of a file, a setting from the environment, and a way to report
errors that scripts can detect.

## Try it

**Step 1. A menu file.** In a new package `cafe`, create `menu.csv` next to `Cargo.toml` (not in
`src`): one item per line, a name and a price in cents.

```csv
# menu.csv
espresso,250
latte,350
mocha,380
```

**Step 2. The program.**

```rust
// src/main.rs
use std::{env, fs, process};

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 {
        eprintln!("usage: cafe <menu file>");
        process::exit(2);
    }
    let path = &args[1];
    let text = match fs::read_to_string(path) {
        Ok(text) => text,
        Err(error) => {
            eprintln!("cannot read {path}: {error}");
            process::exit(1);
        }
    };
    let shout = env::var("CAFE_SHOUT").is_ok();
    for line in text.lines() {
        let line = if shout { line.to_uppercase() } else { line.to_string() };
        println!("{line}");
    }
}
```

**Step 3. Run it with an argument.** Words after `--` are passed to your program instead of to Cargo:

```bash
cargo run -- menu.csv
```

```text
espresso,250
latte,350
mocha,380
```

**Step 4. Run it with a setting.** On macOS and Linux, put the variable in front of the command:

```bash
CAFE_SHOUT=1 cargo run -- menu.csv
```

```text
ESPRESSO,250
LATTE,350
MOCHA,380
```

In PowerShell, set it first and remove it afterwards: `$env:CAFE_SHOUT=1; cargo run -- menu.csv`, then
`Remove-Item Env:CAFE_SHOUT`.

**Step 5. Run it with a missing file.**

```bash
cargo run -- missing.csv
```

```text
cannot read missing.csv: The system cannot find the file specified. (os error 2)
```

The error text comes from the operating system, so it differs on macOS and Linux (`No such file or
directory (os error 2)`).

## Arguments

> **Key idea:** `env::args()` is an **iterator** over the words of the command line, starting with the
> program's own path.

`env::args().collect()` gathers them into a `Vec<String>` (lesson 10.2). `args[0]` is the path of the
program itself; the first word you typed is `args[1]`. The `if args.len() < 2` check comes first, so
`&args[1]` can't panic. `env::args()` panics if an argument isn't valid Unicode; `env::args_os()`
exists for that rare case.

## Files

> **Key idea:** `fs::read_to_string(path)` reads a whole file into a `String`, **or returns an error**.

It returns `Result<String, std::io::Error>`, because files go missing, can't be read, or aren't valid
UTF-8. The `match` handles both cases (lesson 6.2). `text.lines()` then iterates over the lines,
without their line endings. A relative path such as `menu.csv` is looked up from the folder you run the
program in, which is why the file goes next to `Cargo.toml` when you use `cargo run`.

## Environment variables

> **Key idea:** **`env::var("NAME")`** reads a setting from the environment the program was started in.

It returns `Ok(value)` if the variable is set (to valid Unicode), `Err` otherwise; `.is_ok()` turns that
into "is it set at all?". Environment variables suit settings that differ per computer or per run,
without changing the command line. Reading them is safe; **setting** them from Rust with
`env::set_var` is an `unsafe` operation in the 2024 edition, because it can race with other threads
(lesson 18.4).

## Standard output, standard error and exit codes

> **Key idea:** results go to **standard output**, problems to **standard error**, and the exit code
> says how it ended.

Every program has two output streams. `println!` writes to **standard output**, `eprintln!` to
**standard error**. Both appear in the terminal, but they can be separated: with
`cargo run -- missing.csv > out.txt`, the menu (if any) would go into `out.txt`, while the error
message still shows on screen. That way an error never ends up in the data someone saved.

The **exit code** is a number a program gives back when it ends: 0 means success, anything else a
failure. Scripts and other programs check it. `process::exit(code)` ends the program at once with that
code; this program uses 2 for "called wrongly" and 1 for "couldn't read the file". After step 5, `echo $?`
(macOS/Linux) or `$LASTEXITCODE` (PowerShell) shows 1. Rust's other endings: returning from `main`
normally gives 0, a panic 101 (lesson 6.1), and an `Err` returned from `main` gives 1 (lesson 6.2).

`process::exit` doesn't run the rest of the program, and values aren't dropped on the way out, so use
it at the top level, as here, rather than deep inside the code.

## Common mistakes

- **Using `args[1]` without checking the length.** With no argument, it panics; check first.
- **Leaving out `--` before options.** `cargo run menu.csv` happens to work, but `cargo run --shout`
  makes Cargo itself stop with ``unexpected argument '--shout' found``. Always write `--` first:
  `cargo run -- --shout`.
- **Errors on standard output.** Use `eprintln!` so they don't mix with real output.
- **Putting data files in `src`.** Relative paths start from where you run the program, not from the
  source file.
- **Exiting with 0 after an error.** Scripts will think it worked; use a non-zero code.

## Going further

- *The Rust Programming Language*, [Accepting Command Line Arguments](https://doc.rust-lang.org/book/ch12-01-accepting-command-line-arguments.html),
  [Reading a File](https://doc.rust-lang.org/book/ch12-02-reading-a-file.html),
  [Working with Environment Variables](https://doc.rust-lang.org/book/ch12-05-working-with-environment-variables.html)
  and [Redirecting Errors to Standard Error](https://doc.rust-lang.org/book/ch12-06-writing-to-stderr-instead-of-stdout.html)
- *Standard library*, [`std::env`](https://doc.rust-lang.org/std/env/index.html),
  [`std::fs::read_to_string`](https://doc.rust-lang.org/std/fs/fn.read_to_string.html) and
  [`std::process::exit`](https://doc.rust-lang.org/std/process/fn.exit.html)

## Recap

- `env::args().collect::<Vec<String>>()`: `args[0]` is the program, `args[1]` the first argument.
- `fs::read_to_string(path)` returns a `Result<String, io::Error>`; `lines()` iterates over the text.
- `env::var("NAME")` reads an environment variable as a `Result`.
- `println!` writes results to standard output, `eprintln!` errors to standard error.
- `process::exit(code)` ends the program at once; 0 means success, anything else failure.

**You now know how a Rust program talks to its surroundings.** Next, lesson 13.2 builds the café's
command-line tool on top of the till library.
