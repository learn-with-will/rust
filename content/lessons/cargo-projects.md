---
slug: cargo-projects
title: "Cargo projects"
topic: rust
kind: task
summary: "Create the café's first Rust program with cargo new, then build, run and check it with Cargo, and read your first compiler error."
goal: "Create a project with cargo new, explain Cargo.toml and src/main.rs, use cargo run, build and check, and fix a simple compiler error."
requires: [installing-rust]
api: ["cargo new", "cargo run", "cargo check"]
tags: [cargo, project, hello-world, compiler]
related: [variables-and-mutability, dependencies, release-profiles]
---
## Why you need it

> **Key idea:** Cargo is the **one tool** you use to create, build and run every Rust program.

Corner Café's till program starts small: it prints a welcome line. By the end of this course it
has many files, uses code written by other people, has its own tests and runs a small web server.
Doing all of that by calling the compiler by hand would mean remembering long commands and the
right order to run them in.

Rust comes with a tool that does this work for you. You installed it with Rust in lesson 1.2.

> **Cargo:** Rust's build tool and package manager. It creates projects, calls the compiler for
> you, runs your program and its tests, and downloads the libraries your project uses.

## Try it

Open a terminal in the folder where you keep your projects. These steps work the same on
Windows, macOS and Linux.

**Step 1. Create the project.**

```bash
cargo new cafe
```

```text
    Creating binary (application) `cafe` package
note: see more `Cargo.toml` keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html
```

A **binary** package is one that builds a program you can run. Cargo made a folder called `cafe`
with this inside:

```text
cafe
├── .gitignore
├── Cargo.toml
└── src
    └── main.rs
```

It also made the folder a Git repository (unless it is already inside one), and its `.gitignore`
holds one line, `/target`, for the reason you'll see in step 3.

**Step 2. Run it.**

```bash
cd cafe
cargo run
```

```text
   Compiling cafe v0.1.0 (C:\Users\you\projects\cafe)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.34s
     Running `target\debug\cafe.exe`
Hello, world!
```

This output is from Windows. On macOS and Linux the paths use `/` and the program has no `.exe`.
The folder in brackets is wherever you created the project, and the time will differ.

**Step 3. Run it again.** Type `cargo run` a second time. The `Compiling` line is gone: nothing
changed, so Cargo runs the program it built last time. Everything Cargo builds goes into a new
folder, `target`. It can always be rebuilt from your code, which is why `.gitignore` keeps it out
of Git. The first build also created `Cargo.lock`, explained below.

**Step 4. Make it the café's.** Open `src/main.rs` in your editor and replace its contents:

```rust
// src/main.rs
fn main() {
    println!("Welcome to Corner Café!");
    println!("Today's special: flat white");
}
```

Run `cargo run` again. Cargo sees the change, compiles, and runs the new program:

```text
Welcome to Corner Café!
Today's special: flat white
```

**Step 5. Check without running.**

```bash
cargo check
```

`cargo check` makes sure the code compiles but doesn't produce a program, so it's usually faster
than a build. Many Rust programmers run it often while they write code.

**Step 6. Meet the compiler.** Delete the semicolon at the end of the first `println!` line and
run `cargo run`:

```text
error: expected `;`, found `println`
 --> src\main.rs:2:40
  |
2 |     println!("Welcome to Corner Café!")
  |                                        ^ help: add `;` here
3 |     println!("Today's special: flat white");
  |     ------- unexpected token

error: could not compile `cafe` (bin "cafe") due to 1 previous error
```

Read it from the top: **what** is wrong (a `;` was expected), **where** (file `src\main.rs`, line 2,
column 40), the line itself with a `^` under the spot, and a `help:` line with the fix. Put the
semicolon back and the program runs again. Rust's error messages are this detailed on purpose;
lesson 3.5 shows how to read longer ones.

## The project files

> **Key idea:** `Cargo.toml` **describes** the project; `src/main.rs` **is** the program.

`Cargo.toml` is written in TOML, a simple settings format of headings and `key = value` lines:

```toml
# Cargo.toml
[package]
name = "cafe"
version = "0.1.0"
edition = "2024"

[dependencies]
```

- **`[package]`** starts the section about this package: its `name`, its own `version`, and the
  **edition** of Rust it is written in. `cargo new` writes the newest edition, 2024 (lesson 1.1
  explains editions).
- **`[dependencies]`** is where you list libraries from other people. It is empty for now;
  lesson 7.4 adds the first one.

`src/main.rs` holds the code. Cargo expects your source files inside `src`; the top folder is for
settings, a README and the like.

- **`fn main() { ... }`** defines a function called `main`. Every Rust program starts by running
  `main`. Lesson 2.4 covers functions in detail.
- **`println!("...");`** prints a line of text. The `!` means `println!` is a **macro**, not a
  normal function: a piece of code that writes more code for you when the program is compiled.
  For now, remember to type the `!`. Lesson 18.3 explains macros.
- **The `;`** ends the line's instruction, which is what step 6 showed.

`Cargo.lock` records the exact version of every library the project uses, so every build uses
the same ones. Cargo writes it; you never edit it by hand. With no libraries yet, it only lists
`cafe` itself.

## Cargo commands

> **Key idea:** Cargo calls the compiler, `rustc`, **for you**, and only when something changed.

When you type `cargo run`, this happens:

```sequence
@steps
actor you: You | cargo run @neutral
actor cargo: Cargo | build tool @primary
actor rustc: rustc | the compiler @amber
you -> cargo: cargo run
= Cargo reads Cargo.toml to learn the package's name and edition.
cargo -> rustc: compile src/main.rs
= Only if the code changed since the last build. The program lands in target/debug.
note cargo: starts target/debug/cafe
= Your program runs, and its output appears in your terminal.
```

| Command | What it does |
|---|---|
| `cargo new name` | creates a new project folder |
| `cargo build` | compiles into `target/debug` |
| `cargo run` | builds if needed, then runs |
| `cargo check` | checks that it compiles, makes no program |
| `cargo build --release` | compiles with optimizations into `target/release` |

A **release** build makes a faster program but takes longer to compile. So you use the normal
(`dev`) build while you work, and `--release` for the version you hand to users. Lesson 12.1 covers
the difference.

You can call the compiler yourself: `rustc main.rs` turns one file into a program. That is fine
for a single file, but as soon as a project has several files or libraries, Cargo is the tool to
use, and this course uses it everywhere.

## Common mistakes

- **Running Cargo in the wrong folder.** Outside the project you get `error: could not find
  Cargo.toml in ... or any parent directory`. `cd` into the folder that holds `Cargo.toml`.
- **Forgetting the `!`.** `println("...")` fails with ``cannot find function `println` in this
  scope``, and the help line says "use `!` to invoke the macro".
- **Leaving out a `;`.** Each instruction inside `main` ends with a semicolon, as step 6 showed.
- **Editing files in `target`.** Cargo overwrites them on the next build. Change the code in `src`.
- **Putting code outside `src`.** Cargo looks for the program in `src/main.rs`.

## Going further

- *The Rust Programming Language*, [Hello, World!](https://doc.rust-lang.org/book/ch01-02-hello-world.html)
  and [Hello, Cargo!](https://doc.rust-lang.org/book/ch01-03-hello-cargo.html)
- *The Cargo Book*, [First Steps with Cargo](https://doc.rust-lang.org/cargo/getting-started/first-steps.html)
  and [The Manifest Format](https://doc.rust-lang.org/cargo/reference/manifest.html)

## Recap

- `cargo new name` creates a project: `Cargo.toml`, `src/main.rs`, `.gitignore` and a Git
  repository.
- `Cargo.toml` describes the package and its dependencies; `Cargo.lock` pins exact versions.
- Every program starts in `fn main`; `println!` is a macro, so it needs the `!`.
- `cargo run` builds when needed and runs; `cargo check` only checks; builds go into `target`.
- Compiler errors say what is wrong, where, and often how to fix it.

**You now know how to create, build and run a Rust program with Cargo.** Next, lesson 2.1 starts
the basics of the language with variables, and why Rust doesn't let you change them unless you
say so.
