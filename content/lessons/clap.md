---
slug: clap
title: "Clap"
topic: popular-crates
kind: task
summary: "Let Clap parse the command line: describe the café tool's commands, arguments and options as Rust types with derive, and get help, versions and errors for free."
goal: "Define a command line with clap's derive API (Parser, Subcommand, arg attributes), read its generated help and errors, and connect it to the café library."
requires: [cafe-cli, enums, macros]
api: ["#[derive(Parser)]", "#[derive(Subcommand)]", "#[arg(long)]"]
tags: [clap, cli, crates, arguments]
related: [cafe-cli, arguments-files-and-exit-codes, serde]
---
## Why you need it

> **Key idea:** with **Clap**, you describe the command line as **types**, and it writes the parsing,
> the help and the error messages.

The tool from lesson 13.2 reads `env::args()` by hand: a `let ... else` for the two words, a `match` on
the command, a usage string kept up to date by hand. Every new option (`--cents`, `--verbose`) means
more of that code, and there's no `--help`. Clap ("Command Line Argument Parser") is the crate most Rust
command-line programs use instead.

## Try it

**Step 1. Add Clap** with its `derive` feature:

```bash
cargo add clap --features derive
```

```toml
# Cargo.toml
[package]
name = "cafe"
version = "0.1.0"
edition = "2024"

[dependencies]
clap = { version = "4.6.10", features = ["derive"] }
```

**Step 2. Describe the command line.** The whole program is a struct:

```rust
// src/main.rs
use clap::{Parser, Subcommand};
use std::path::PathBuf;

/// Corner Café command-line tools
#[derive(Parser)]
#[command(name = "cafe", version)]
struct Cli {
    #[command(subcommand)]
    command: Command,
}
```

Each subcommand is an enum variant, and its fields are its arguments:

```rust
// src/main.rs (continued)
#[derive(Subcommand)]
enum Command {
    /// Print the menu
    Menu {
        /// The menu file
        file: PathBuf,
    },
    /// Add up an order such as latte:2 croissant
    Bill {
        /// The menu file
        file: PathBuf,
        /// Order lines, item[:cups]
        #[arg(required = true)]
        items: Vec<String>,
        /// Print the total in cents
        #[arg(long)]
        cents: bool,
    },
}
```

```rust
// src/main.rs (continued)
fn main() {
    let cli = Cli::parse();
    match cli.command {
        Command::Menu { file } => println!("menu from {}", file.display()),
        Command::Bill { file, items, cents } => {
            println!("bill {items:?} from {}, cents: {cents}", file.display())
        }
    }
}
```

- `#[derive(Parser)]` and `#[derive(Subcommand)]` are derive macros (lesson 18.3) that generate the
  parsing code. `Cli::parse()` reads `env::args()`, fills in the struct, or prints an error and exits.
- The `///` documentation comments (lesson 11.2) become the help texts.
- A plain field (`file`) is a **positional argument**; a `Vec<String>` takes all remaining words;
  `#[arg(long)]` on a `bool` makes an option, `--cents`.
- `PathBuf` is the standard type for a file path, and `version` takes the version from `Cargo.toml`.

**Step 3. Use it.**

```bash
cargo run -- bill menu.csv latte:2 croissant --cents
```

```text
bill ["latte:2", "croissant"] from menu.csv, cents: true
```

## What you get for free

```bash
cargo run -- --help
```

```text
Corner Café command-line tools

Usage: cafe.exe <COMMAND>

Commands:
  menu  Print the menu
  bill  Add up an order such as latte:2 croissant
  help  Print this message or the help of the given subcommand(s)

Options:
  -h, --help     Print help
  -V, --version  Print version
```

(On macOS and Linux the usage line says `cafe`, without `.exe`.) `cafe bill --help` lists the bill's
own arguments and the `--cents` option, with your comments as descriptions. Mistakes get clear
messages, and exit code 2, the usual code for "called wrongly":

```bash
cargo run -- bill menu.csv
```

```text
error: the following required arguments were not provided:
  <ITEMS>...

Usage: cafe.exe bill <FILE> <ITEMS>...

For more information, try '--help'.
```

`--version` prints `cafe 0.1.0`.

## Connecting the library

The café's library from lesson 13.2 stays the same. Only `main.rs` changes: the hand-written argument
handling disappears, and `run` receives a ready-made `Cli`:

```rust
// src/main.rs (excerpt)
fn run(cli: Cli) -> Result<(), Box<dyn Error>> {
    match cli.command {
        Command::Menu { file } => {
            for item in parse_menu(&fs::read_to_string(file)?)? {
                println!("{:<9} {:>6}", item.name, euros(item.price_cents));
            }
        }
        Command::Bill { file, items } => {
            let menu = parse_menu(&fs::read_to_string(file)?)?;
            println!("Total: {} euros", euros(bill(&menu, &items)?));
        }
    }
    Ok(())
}
```

With this `run` (and `--cents` left out), `cargo run -- bill menu.csv latte:2 croissant` prints
`Total: 9.80 euros` as before, and the library's unit, integration and doc tests still pass, because the
library didn't change. That's lesson 11.2's thin `main.rs` paying off.

## Common mistakes

- **Forgetting the `derive` feature.** `#[derive(Parser)]` isn't found without it.
- **Plain comments (`//`) above fields.** Only `///` doc comments become help text.
- **Parsing `env::args()` by hand next to Clap.** Let `Cli::parse()` do it all.
- **Making an option without `#[arg(long)]` (or `short`).** A plain field is positional.

## Going further

- docs.rs: [clap](https://docs.rs/clap/4.6.10/clap/), the [derive tutorial](https://docs.rs/clap/4.6.10/clap/_derive/_tutorial/index.html)
  and the [derive reference](https://docs.rs/clap/4.6.10/clap/_derive/index.html)
- *Command Line Applications in Rust*, [rust-cli.github.io/book](https://rust-cli.github.io/book/)

## Recap

- `#[derive(Parser)]` on a struct and `#[derive(Subcommand)]` on an enum describe the command line.
- Fields are positional arguments; `Vec` takes the rest; `#[arg(long)]` makes options.
- `///` comments become help texts; `--help` and `--version` come for free.
- Mistakes print a clear error and exit with code 2.
- A thin `main.rs` makes swapping the argument handling easy.

**You've finished chapter 19: Serde and Clap cover data and command lines.** Next, the final project
builds the café's order server, starting with a single-threaded web server in lesson 20.1.
