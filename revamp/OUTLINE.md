# Rust course outline

Generated from `revamp/outline.json` by `revamp/build.py`. Status: ⬜ to write, ✅ written and checked.
"Source" = the official pages the lesson is checked against (Book = *The Rust Programming Language*, Rust 1.98+, edition 2024).

## Track: Foundations (beginner)

_From installing Rust to the café's till program: values, ownership, structs, enums, collections and errors. Read in order._

### 1. Rust

_What Rust is, how to install it, and your first Cargo project._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 1.1 | **Rust** | `rust` | Concept | A compiled language; memory safety without a garbage collector; the compiler as a strict helper; editions and the six-week release train. | Book Introduction, App. E, App. G | ✅ |
| 1.2 | **Installing Rust** | `installing-rust` | How-to | rustup on Windows (Visual Studio C++ build tools), macOS and Linux; rustc --version, cargo --version; rustup update, rustup doc; rust-analyzer. | Book 1.1; rust-lang.org/tools/install; rustup book | ✅ |
| 1.3 | **Cargo projects** | `cargo-projects` | How-to | cargo new; Cargo.toml and src/main.rs; fn main and println!; cargo run, build, check; target/ and Cargo.lock; rustc on its own. | Book 1.2, 1.3; Cargo Book | ✅ |

### 2. Basics

_Variables, types, functions and control flow: the building blocks of every Rust program._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 2.1 | **Variables and mutability** | `variables-and-mutability` | Concept | let, immutable by default; mut; the error when you forget it; constants; shadowing vs. mut. | Book 3.1 | ✅ |
| 2.2 | **Numbers, booleans and characters** | `scalar-types` | Concept | Integer types; prices in cents, not floats; overflow (debug panics, release wraps); as casts; bool; char; type inference. | Book 3.2; std primitive types | ✅ |
| 2.3 | **Tuples and arrays** | `tuples-and-arrays` | Concept | Tuples and destructuring; fixed-length arrays; indexing and the out-of-bounds panic. | Book 3.2 | ✅ |
| 2.4 | **Functions** | `functions` | Concept | fn, typed parameters, return types; statements vs. expressions; the mismatched-types error from an extra semicolon; comments. | Book 3.3, 3.4 | ✅ |
| 2.5 | **Control flow** | `control-flow` | Concept | if as an expression; loop with a break value, while, for over ranges and arrays; loop labels. | Book 3.5 | ✅ |
| 2.6 | **Project: the price calculator** | `price-calculator` | Project | Print the menu, read an item number and a quantity from the keyboard, print the price. | Book 2 | ✅ |

### 3. Ownership

_How Rust frees memory without a garbage collector: ownership, borrowing and slices._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 3.1 | **The stack and the heap** | `stack-and-heap` | Concept | Why a language must decide when memory is freed; stack and heap in plain words; String vs. a string literal. | Book 4.1 | ✅ |
| 3.2 | **Ownership** | `ownership` | Concept | The three ownership rules; scope and dropping; moves and the borrow-of-moved-value error; clone; Copy types; ownership through function calls. | Book 4.1 | ✅ |
| 3.3 | **References and borrowing** | `references-and-borrowing` | Concept | & and &mut; many readers or one writer; the bug this prevents; dangling references refused at compile time. | Book 4.2 | ✅ |
| 3.4 | **Slices** | `slices` | Concept | A view into part of a collection; &str and &[T]; ranges count bytes; why functions take &str. | Book 4.3 | ✅ |
| 3.5 | **Borrow checker errors** | `borrow-checker-errors` | Fix it | Reading a Rust error; use after move, mutable borrow while reading, two mutable borrows, returning a reference to a local, assigning twice. | Book 4; Compiler Error Index | ✅ |

### 4. Structs and enums

_Your own types: structs with methods, enums with data, and pattern matching._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 4.1 | **Structs** | `structs` | Concept | struct MenuItem; field init shorthand, update syntax; tuple and unit structs; derive(Debug), {:?}, {:#?}, dbg!. | Book 5.1, 5.2 | ✅ |
| 4.2 | **Methods** | `methods` | Concept | impl blocks; &self, &mut self, self; associated functions; Self; automatic referencing. | Book 5.3 | ✅ |
| 4.3 | **Enums** | `enums` | Concept | enum Size; variants with data; methods on enums; Option<T> instead of null. | Book 6.1 | ✅ |
| 4.4 | **The match expression** | `match` | Concept | Exhaustive matching and the non-exhaustive-patterns error; binding variant data; matching Option; _ as a catch-all. | Book 6.2 | ✅ |
| 4.5 | **if let and let else** | `if-let-and-let-else` | Concept | Short forms when one case matters; let ... else for early returns; let chains (Rust 1.88+, edition 2024). | Book 6.3; Rust 1.88 release notes | ✅ |

### 5. Collections

_Vectors, strings and hash maps: storing many values that can grow._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 5.1 | **Vectors** | `vectors` | Concept | Vec<T>; vec!, push, [i] vs. get; looping with & and &mut; why pushing while holding a reference is refused; an enum for mixed values. | Book 8.1 | ✅ |
| 5.2 | **Strings** | `strings` | Concept | String vs. &str; push_str, +, format!; UTF-8 (Café = 4 characters, 5 bytes); no indexing; chars() and bytes(); slicing inside a character panics. | Book 8.2; std String | ✅ |
| 5.3 | **Hash maps** | `hash-maps` | Concept | HashMap for stock; insert, get, the entry API; ownership of keys and values; iteration order is not fixed. | Book 8.3; std HashMap | ✅ |

### 6. Error handling

_Panics for bugs, Result for everything that can go wrong, and the till project._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 6.1 | **Panics** | `panics` | Concept | panic! and what happens; RUST_BACKTRACE=1; panics already met; when panicking is right. | Book 9.1, 9.3 | ✅ |
| 6.2 | **Result and the ? operator** | `result-and-question-mark` | Concept | Result<T, E>; match on Ok and Err; unwrap and expect; ? to pass errors up; ? with Option; main returning Result. | Book 9.2 | ✅ |
| 6.3 | **Project: the café till** | `cafe-till` | Project | Track 1 in one program: menu, sizes, stock, orders from the keyboard, errors as Result, an aligned receipt. | Book 2-9 | ✅ |

## Track: Real programs (intermediate)

_Split the till into a library and a command-line tool, make it generic, test it, and use the Rust toolchain the way professionals do._

### 7. Packages and modules

_Organizing code into crates, modules and files, and using other people's crates._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 7.1 | **Packages and crates** | `packages-and-crates` | Concept | Binary and library crates, packages, the crate root; src/lib.rs next to src/main.rs. | Book 7.1 | ✅ |
| 7.2 | **Modules and privacy** | `modules-and-privacy` | Concept | mod; private by default and pub; crate::, super::, self:: paths; struct fields vs. enum variants; use, as, pub use. | Book 7.2-7.4 | ✅ |
| 7.3 | **Modules in files** | `modules-in-files` | How-to | Moving modules into files; folders for nested modules; mod declares, it doesn't import. | Book 7.5; Reference: modules | ✅ |
| 7.4 | **Dependencies** | `dependencies` | How-to | crates.io and docs.rs; cargo add rand; version requirements, Cargo.lock, cargo update; features; publishing in brief. | Book 2, 14.2; Cargo Book | ✅ |

### 8. Generics and traits

_Writing code once for many types, and describing shared behaviour._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 8.1 | **Generics** | `generics` | Concept | Generic functions, structs, enums and methods; no run-time cost. | Book 10.1 | ✅ |
| 8.2 | **Traits** | `traits` | Concept | A Priced trait; implementing it; default methods; the orphan rule. | Book 10.2 | ✅ |
| 8.3 | **Trait bounds** | `trait-bounds` | Concept | impl Trait parameters, <T: Trait>, +, where; returning impl Trait; blanket implementations. | Book 10.2 | ✅ |
| 8.4 | **Standard library traits** | `standard-traits` | Concept | Display, Debug, Clone and Copy, PartialEq/Eq, PartialOrd/Ord, Hash, Default, From and Into; derive. | Book 10.2, App. C; std docs | ✅ |
| 8.5 | **Custom error types** | `custom-error-types` | Concept | An OrderError enum; Display and std::error::Error; From for ?; Box<dyn Error> in short. | Book 9.2; std Error | ✅ |

### 9. Lifetimes

_How the compiler proves that every reference points at live data._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 9.1 | **Lifetimes** | `lifetimes` | Concept | References never outlive their data; lifetime annotations in signatures; what 'a promises. | Book 10.3 | ✅ |
| 9.2 | **Lifetime elision and 'static** | `lifetime-elision` | Concept | Structs holding references; the three elision rules; what 'static really means. | Book 10.3; Reference: lifetime elision | ✅ |
| 9.3 | **Lifetime errors** | `lifetime-errors` | Fix it | Missing lifetime specifier, does not live long enough, returning a reference to a local; owning the data instead. | Book 10.3; Compiler Error Index | ✅ |

### 10. Closures and iterators

_Functions as values, and processing collections step by step._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 10.1 | **Closures** | `closures` | Concept | Capturing by reference, mutable reference and move; Fn, FnMut, FnOnce; sort_by_key. | Book 13.1 | ✅ |
| 10.2 | **Iterators** | `iterators` | Concept | The Iterator trait and next; iter, iter_mut, into_iter; laziness; adapters vs. consumers. | Book 13.2 | ✅ |
| 10.3 | **Iterator adapters** | `iterator-adapters` | How-to | The bill with map, filter, sum; enumerate, zip, rev, take, fold; collect; any, all, find; loops vs. iterators. | Book 13.2-13.4; std Iterator | ✅ |

### 11. Testing

_Automated tests for the till: unit, integration and documentation tests._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 11.1 | **Unit tests** | `unit-tests` | How-to | #[cfg(test)], #[test], assert!, assert_eq!, should_panic, Result tests; running some tests, --show-output, #[ignore]. | Book 11.1, 11.2 | ✅ |
| 11.2 | **Integration and documentation tests** | `integration-and-doc-tests` | How-to | The tests/ folder; a thin main.rs; /// examples run by cargo test; cargo doc. | Book 11.3, 14.2; rustdoc book | ✅ |

### 12. Tooling

_Build profiles, workspaces, formatting and linting._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 12.1 | **Release profiles** | `release-profiles` | Concept | dev and release; cargo build --release; opt-level; overflow checks; [profile.*]. | Book 14.1; Cargo Book: profiles | ✅ |
| 12.2 | **Workspaces** | `workspaces` | How-to | cafe-core, cafe-cli and cafe-server in one workspace; one Cargo.lock and target/; path dependencies; cargo install. | Book 14.3, 14.4 | ✅ |
| 12.3 | **rustfmt and Clippy** | `rustfmt-and-clippy` | How-to | cargo fmt; cargo clippy and lints; fixing real warnings; allowing a lint on purpose; rust-analyzer. | Book App. D; Clippy docs; rustc book: lints | ✅ |

### 13. Command-line programs

_Arguments, files, standard error and exit codes, and the café's command-line tool._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 13.1 | **Arguments, files and exit codes** | `arguments-files-and-exit-codes` | How-to | std::env::args; fs::read_to_string; env::var; eprintln!; process::exit. | Book 12.1-12.6; std env, fs, process | ✅ |
| 13.2 | **Project: the café command-line tool** | `cafe-cli` | Project | cafe menu and cafe bill: a library with a thin binary, a menu file, custom errors, tests, no Clippy warnings. | Book 12 | ✅ |

## Track: Advanced Rust (advanced)

_Deep dives, picked as you need them: smart pointers, concurrency, async, trait objects, macros and unsafe code, then the final project._

### 14. Smart pointers

_Box, Drop, Rc, Weak and RefCell: ownership beyond one owner and one scope._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 14.1 | **Box and Deref** | `box-and-deref` | Concept | Box<T> on the heap; recursive types; the Deref trait and deref coercion. | Book 15.1, 15.2 | ✅ |
| 14.2 | **The Drop trait** | `drop-trait` | Concept | Code that runs at the end of scope; drop order; std::mem::drop. | Book 15.3 | ✅ |
| 14.3 | **Rc and Weak** | `rc-and-weak` | Concept | Several owners with Rc<T>; the reference count; cycles leak; Weak<T>. | Book 15.4, 15.6 | ✅ |
| 14.4 | **RefCell and interior mutability** | `refcell` | Concept | Changing data behind a shared reference; borrow rules checked at run time; Rc<RefCell<T>>; Cell. | Book 15.5 | ✅ |

### 15. Concurrency

_Threads, channels and shared state, checked by the compiler._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 15.1 | **Threads** | `threads` | Concept | thread::spawn, join, move closures; scoped threads. | Book 16.1; std thread | ⬜ |
| 15.2 | **Channels** | `channels` | How-to | mpsc::channel from the till to the kitchen; several senders; the loop ends when senders are dropped. | Book 16.2 | ⬜ |
| 15.3 | **Mutex and Arc** | `mutex-and-arc` | Concept | Arc<Mutex<...>> for shared stock; lock guards; deadlocks; atomics in brief. | Book 16.3; std sync | ⬜ |
| 15.4 | **Send and Sync** | `send-and-sync` | Concept | Why Rc can't cross threads and Arc can; the marker traits; data races vs. race conditions. | Book 16.4; Rustonomicon: races | ⬜ |

### 16. Async

_Waiting for many things at once without a thread for each._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 16.1 | **Futures and async/await** | `futures-and-async-await` | Concept | async fn and .await; futures are lazy; no runtime in std; concurrency vs. parallelism. | Book 17.1, 17.6; Async Book | ⬜ |
| 16.2 | **Async with Tokio** | `async-with-tokio` | How-to | #[tokio::main], tokio::spawn, join!, sleep and timeout; blocking calls and spawn_blocking. | Book 17.2, 17.3; Tokio docs | ⬜ |
| 16.3 | **The Future trait** | `future-trait` | Concept | Future and poll; Pin in plain words; streams; async functions in traits. | Book 17.4, 17.5 | ⬜ |

### 17. Trait objects and patterns

_Values of different types behind one trait, and every kind of pattern._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 17.1 | **Trait objects** | `trait-objects` | Concept | Is Rust object-oriented?; Vec<Box<dyn Priced>>; static vs. dynamic dispatch; dyn compatibility; generics or trait objects. | Book 18.1, 18.2; Reference: traits | ⬜ |
| 17.2 | **Patterns** | `patterns` | Concept | Every place patterns appear; refutable and irrefutable; destructuring; ranges, |, guards, @, .. | Book 19 | ⬜ |
| 17.3 | **The state pattern** | `state-pattern` | Concept | An order's life as trait-object states and as types the compiler checks; trade-offs. | Book 18.3 | ⬜ |

### 18. Advanced features

_Advanced traits and types, macros, and unsafe Rust._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 18.1 | **Advanced traits** | `advanced-traits` | Concept | Associated types; operator overloading; supertraits; the newtype pattern; fully qualified syntax. | Book 20.2 | ⬜ |
| 18.2 | **Advanced types and functions** | `advanced-types-and-functions` | Concept | Type aliases; the never type (stable since 1.100); DSTs and Sized; function pointers; returning closures. | Book 20.3, 20.4; Rust 1.100 release notes | ⬜ |
| 18.3 | **Macros** | `macros` | Concept | Macros vs. functions; macro_rules!; derive, attribute and function-like procedural macros. | Book 20.5; Reference: macros | ⬜ |
| 18.4 | **Unsafe Rust** | `unsafe-rust` | Concept | What unsafe allows and doesn't switch off; raw pointers; unsafe extern blocks; safe APIs around unsafe code; Miri. | Book 20.1; Rustonomicon; Edition Guide | ⬜ |

### 19. Popular crates

_Two crates almost every Rust program uses: Serde and Clap._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 19.1 | **Serde** | `serde` | How-to | derive(Serialize, Deserialize); the menu as JSON with serde_json; renamed fields; errors from bad JSON. | serde.rs; docs.rs serde_json | ⬜ |
| 19.2 | **Clap** | `clap` | How-to | The command-line tool rebuilt with clap's derive API: subcommands, options, generated --help. | docs.rs clap | ⬜ |

### 20. Final project

_A multithreaded order server for the café, built with the standard library only._

| # | Lesson | Slug | Kind | Content | Source | Status |
|---|---|---|---|---|---|---|
| 20.1 | **A single-threaded web server** | `single-threaded-server` | How-to | TcpListener; reading the request line; sending the menu page; why one slow request blocks everyone. | Book 21.1 | ⬜ |
| 20.2 | **A thread pool** | `thread-pool` | How-to | Worker threads fed through a channel; Arc<Mutex<Receiver>>; why not a thread per request. | Book 21.2 | ⬜ |
| 20.3 | **Project: the café order server** | `cafe-order-server` | Project | Menu page and an order route, shared stock, graceful shutdown with Drop, tests, curl and a browser. | Book 21.3 | ⬜ |

**20 chapters, 70 lessons**, 51 written.
