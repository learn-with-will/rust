# Rust course: plan

Draft, 2026-11-30. Goal: a new **Rust** course for the portal, built the same way as the rebuilt
Docker & DevOps course: the **guided** format on the shared course shell, an ordered path in tracks
and chapters, chapters and lessons named by nouns, lessons that are easy to read, one running
example, and **nothing that isn't backed by the official documentation**. Unlike Docker, Rust code
can be compiled and run on this machine, so every example and every compiler error in the course
comes from a real run (decision 1 in §7).

**Approved 2026-11-30 with the defaults in §7** (rustup install, rand/Tokio/Serde/Clap, 70 lessons,
#B7410E with a custom logo, Corner Café's till).

## Status

- **Step 0 done (2026-11-30):** Rust **1.100.1** installed with rustup (`rustup-init.exe` from
  win.rustup.rs, SHA-256 matched rust-lang.org's published checksum), stable MSVC toolchain linking
  with the existing Visual Studio 2019 C++ tools; Cargo 1.100.1, Clippy 0.1.100, rustfmt 1.11.0.
  Checked by running: `cargo new` writes `edition = "2024"`; overflow panics in a debug build
  ("attempt to add with overflow", exit code 101) and wraps in release; "Café" `len()` 5,
  `chars().count()` 4; `char` is 4 bytes; `HashMap` order changes between runs;
  `std::env::set_var` is an error E0133 outside `unsafe` in edition 2024; `extern` blocks must be
  `unsafe extern`; panic messages now name the thread id (`thread 'main' (8756) panicked`). From the
  bundled release notes: `thread::scope` 1.63, async fn in traits 1.75, `#[expect]` 1.81. The Book's
  async chapter uses `cargo add trpl`. Still to check in their chapters: rand 0.10, Tokio 1.54 and
  clap 4.6 APIs. The full Rust docs are installed offline (`rustup doc`) and used for checking.
- **Step 1 done:** local repo `rust/` (branch `revamp/guided`, no remote yet), `course.json`,
  `revamp/make_outline.py` → `revamp/outline.json` → `revamp/build.py` → `content/topics.json` and
  `revamp/OUTLINE.md`; deploy workflow copied from the shell. Lab folder `rust-lab/` with
  `check_lesson.py`; private shell worktree `course-shell-rust` (detached `c9ce0d7`, `node_modules`
  is a junction: unlink it before removing the worktree); launch entry `rust-dev` (4210).
- **Step 2 written, waiting for your review:** 1.3 *Cargo projects* and 3.2 *Ownership*. Every code
  block compiled and run with 1.100.1, and every output and error block matches the run
  (`check_lesson.py`). Both pages have no sideways scroll at 375 px. `validate` reports only the
  missing quiz (written per chapter in step 3).
- **Track 1 written (2026-11-30, "Continue Track 1"):** chapters 1–6, 25 lessons, 69 quiz questions,
  about 100 glossary terms, one commit per chapter. `validate` passes; all 25 pages fit at 375 px
  (one table in 1.1 narrowed). Every `// src/main.rs` block re-run by `rust-lab/check_lesson.py`,
  which now also fails on compiler warnings the lesson doesn't show and ignores panic thread ids.
  The two projects are lab programs (`rust-lab/price-calculator`, `rust-lab/cafe-till`), rustfmt- and
  Clippy-clean, run with typed input; lesson code is generated from / compared with those files.
  Learned while writing: the derived `Debug` doesn't count as reading a field (dead-code warning,
  now taught in 4.1); rustc widens the error gutter when a message reaches line 10+; lesson 6.2
  delivers the "ask again" loop promised in 2.6. Waiting at step 4 (check-in).
- **Track 2 written (2026-11-30, "Continue Track 2"):** chapters 7–13, 22 lessons; 47 lessons and
  135 quiz questions in total; one commit per chapter. `validate` passes; all 22 pages fit at 375 px
  (three tables became lists, one group of file blocks split). New checker `rust-lab/check.py`
  handles multi-file lessons: it writes every file block, runs the `cargo` command shown before each
  output block (`cargo test`, `cargo clippy`, `cargo run -- args`, `VAR=1 cargo ...`) and normalizes
  timings, thread ids, build hashes and the project folder; 160 outputs in 44 lessons match. The three
  projects (price-calculator, cafe-till, cafe-cli) are lab programs, rustfmt- and Clippy-clean;
  cafe-cli has unit, integration and doc tests. Corrections found by running: `cargo run menu.csv`
  works without `--` (only options need it); Cargo 1.100 puts test binaries under
  `target\debuguild\<pkg>/<hash>\out\`; edition 2024 prints a merged-doctests line;
  `needless_range_loop` doesn't fire when two arrays share the index; a virtual workspace without
  `resolver` warns; `cargo new` inside a workspace adds the member itself.
- **Track 3 written (2026-11-30 to 2026-12-01, "Continue Track 3"):** chapters 14–20, 23 lessons;
  **all 70 lessons, 199 quiz questions**; `validate --strict` passes; all Track 3 pages fit at 375 px
  (two tables became lists, two groups of file blocks separated). `check.py` matches 230 outputs in 64
  lessons; it gained `UNORDERED` for thread output whose order varies. The six project lessons come from
  lab programs (price-calculator, cafe-till, cafe-cli, server1-3; plus cafe-clap for 19.2's excerpt), all
  rustfmt- and Clippy-clean; servers were exercised with `curl` (timings by curl's own timer).
  Crates used: tokio 1.54.1 (`full`), serde 1.0.229 + serde_json 1.0.154, clap 4.6.10, rand 0.10.4.
  Corrections found by running: the RefCell panic text is "RefCell already borrowed"; `menu!()` with an
  empty `$(...)*` expansion triggers an unused-`mut` warning (lesson now uses a separate empty rule);
  `while let` on `lock()` really holds the lock during the job (fast request 2.64 s vs 0.003 s);
  `Vec<!>` compiles on 1.100; edition 2024 denies references to `static mut` and requires
  `#[unsafe(no_mangle)]`. Next: steps 6–8 (home copy with quiz preview, README, authoring prompt, full
  check, then publish on your OK).
- **Steps 6–7 done (2026-12-01):** home copy (headline, featured code from the ownership lesson, quiz
  preview), README with a not-affiliated note, `prompts/rust-authoring-prompt.md` with the
  volatile-facts table. Browser check: home, lessons page with the three tracks, "Next" across chapter
  and track boundaries (none after the last lesson), a quick quiz, dark mode at 375 px. Only step 8
  (publish) is left, on your OK.
- **Published 2026-12-01 (step 8):** repo `learn-with-will/rust` created under the org, `main` pushed,
  Pages enabled (Actions); deploy run 46565155995 succeeded (build + deploy). Live at
  https://learn-with-will.github.io/rust/ : home, deep links, file tabs with Rust highlighting and a quiz
  checked. Portal card added in learn-with-will.github.io (6f58a49: Language category, Intermediate,
  70 lessons, 9 h, #B7410E, custom hexagon mark) and checked live. Cleanup done: launch entry
  `rust-dev`, worktree `course-shell-rust` (junction unlinked first), `rust-lab`; the checker now lives
  in `revamp/tools/`. Rust 1.100.1 stays installed unless you want it removed (`rustup self uninstall`).
- **Shell note:** a sequence diagram's minimum width is 9 rem per actor + 3 rem, so a 3-actor
  diagram (480 px) scrolls inside its own box on a phone (302 px column). Same in the Docker course;
  a shell change, if wanted, goes on its own branch.

---

## 1. What carries over from the Docker course, and what is new

| | Docker course (reference) | Rust course |
|---|---|---|
| App | content-only repo on the shared shell, `format: "guided"`, `tracks`, 4 `kinds` | the same |
| Kinds | Concept, How-to, Project, Fix it | the same |
| Lesson frame | *Why you need it* → noun sections → *Common mistakes* → *Recap* | the same, plus a *Going further* link to the official page each lesson is based on |
| Build pipeline | `revamp/outline.json` → `revamp/build.py` → `content/topics.json`, `revamp/OUTLINE.md`; quiz and glossary per chapter in `revamp/quiz/`, `revamp/glossary/` | the same (script copied and simplified: no old bites, no aliases) |
| Old content | 96 bites + 24 React lessons → `aliases`, `legacy.json` | none: a new course, nothing to redirect |
| Size | 18 chapters, 59 lessons, 218 questions | 20 chapters, **70 lessons**, about 200–220 questions (§4, size is decision 3) |
| Running example | Corner Café's ordering app | Corner Café's **till program** (§3) |
| Checking | docs only (Docker couldn't be installed) | every snippet compiled and run with Rust 1.100 (§5) |
| Repo | `learn-with-will/docker` | `learn-with-will/rust` (does not exist yet; checked today), live at `learn-with-will.github.io/rust/` |

---

## 2. Rules for every lesson (from the Docker and Angular revamps)

- **Chapter and lesson titles are nouns** (*Ownership*, *Slices*, *Trait objects*), never
  commands, questions or "Pitfall: ..." titles.
- **One lesson covers one small topic in full, and each idea is taught once.** Later lessons link
  back instead of re-explaining (moves are taught in 3.2; 15.1 only adds what `move` closures change).
- **Length:** 900–1,200 words (6–8 minutes). If a topic needs more, split it; never pad.
- **Frame:** *Why you need it* (a real problem at the café) → sections named by nouns, each starting
  with `> **Key idea:** ... **one bold word** ...` → *Common mistakes* (1–5) → *Recap* (3–6 points)
  → closing line "**You now know ...** Next, ...". How-to lessons have a `## Try it`; projects use the
  fixed project sections; Fix-it lessons use *What you see / Why it happens / How to fix it / Recap*.
- **Plain language for the target learner:** someone who has written a little code in another
  language (variables, `if`, loops, functions) but has never managed memory and never used Rust.
  Every term is explained the first time it appears; no lesson uses a term that a later lesson
  teaches (*trait* waits for 8.2; where Rust syntax forces an early use, as with `println!` being a
  macro, the lesson says so in one sentence and points to the lesson that explains it).
- **Myths** as `> **You might think:** / > **Actually:**`: "Rust has a garbage collector", "Rust
  programs can't leak memory", "`unsafe` turns off the borrow checker", "`'static` means the value
  lives forever", "`String` and `&str` are the same thing", "integer overflow always crashes",
  "`.len()` counts characters", "iterators are slower than loops", "Rust prevents every race
  condition", "`clone()` is always a mistake".
- **Every version-dependent claim names the release**: "let chains need Rust 1.88 and the 2024
  edition", written "as of Rust 1.100".
- **Visuals only where they help:** stepped diagrams (at most 3 actors) for a move, a borrow, a value
  being dropped, a message going from the till to the kitchen thread, a request through the thread
  pool; small tables instead of ASCII boxes. No screenshots.
- **Code blocks** start with the file path (`// src/main.rs`, `# Cargo.toml`) so the shell shows a
  file tab; at most 25 lines. Program output and compiler errors go in `text` blocks and are copied
  from real runs (§5).
- **Our own words and our own examples.** The Rust Book is the main source, but no text or example
  is copied from it; the café replaces the Book's examples.

---

## 3. The running example: Corner Café's till

The same café as the Angular, Docker, Kafka and Clean Architecture courses. Here the café wants a
**till program**: it shows the menu, takes orders, keeps track of stock and prints receipts, and it
must never crash in the middle of the lunch rush. The program grows with the course:

- **Track 1:** one `main.rs`. The menu (`MenuItem { name, price_cents }`, prices in cents as whole
  numbers), drink sizes as an enum, stock levels in a `HashMap`, an order read from the keyboard,
  errors returned as `Result` instead of crashing, a formatted receipt.
- **Track 2:** the till becomes a library (`cafe-core`) plus a command-line tool
  (`cafe menu`, `cafe bill latte:2 croissant:1`) that reads the menu from a file, with a `Priced`
  trait for items and combos, its own error type, iterator-based bills, unit, integration and
  documentation tests, and a workspace.
- **Track 3:** the kitchen: order tickets sent from the till to kitchen threads through a channel,
  shared stock behind `Arc<Mutex<...>>`, drinks brewed concurrently with async code, and finally a
  small multithreaded **order server** (standard library only, the same build-up as the Book's final
  project) that serves the menu page and takes orders.
- **Pressure points:** an order that disappears after it was passed to a function (3.2), the
  receipt reading an order while the till changes it (3.3), "Café" counted as 5 letters (5.2), a typo
  in the menu file crashing the till (6.2), two tills sharing one menu (14.3), two baristas updating
  the same stock count (15.3), one slow web request blocking every customer (20.1).

---

## 4. Outline: 3 tracks, 20 chapters, 70 lessons

"Source" = the official pages the lesson is checked against (Book = *The Rust Programming
Language*, the version that assumes Rust 1.98 or later and edition 2024). Slugs are generated at
step 1.

### Track 1: Foundations (beginner)
*From installing Rust to the café's till program: values, ownership, structs, enums, collections and
errors. Read in order.*

#### 1. Rust
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 1.1 | **Rust** | Concept | The café wants a till that is fast and doesn't crash; a compiled language (source code → compiler → a program file); memory safety without a garbage collector, in plain words; the compiler as a strict helper; editions (2024) and a new Rust release every six weeks. | Book Introduction, App. E, App. G |
| 1.2 | **Installing Rust** | How-to | rustup on Windows (with the Visual Studio C++ build tools), macOS and Linux (the `curl` command); `rustc --version`, `cargo --version`; `rustup update`, `rustup doc`; the rust-analyzer editor extension. | Book 1.1; rust-lang.org/tools/install; rustup book |
| 1.3 | **Cargo projects** | How-to | `cargo new cafe`; `Cargo.toml` and `src/main.rs`; `fn main` and `println!`; `cargo run`, `cargo build`, `cargo check`; the `target/` folder and `Cargo.lock`; `rustc` on its own in one paragraph. | Book 1.2, 1.3; Cargo Book |

#### 2. Basics
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 2.1 | **Variables and mutability** | Concept | `let`, immutable by default and why; `mut`; the error when you forget it; constants; shadowing vs. `mut` (a quantity typed as text, then parsed). | Book 3.1 |
| 2.2 | **Numbers, booleans and characters** | Concept | Integer types and how to choose one; prices in cents as integers, not floats (`0.1 + 0.2` shown); overflow (panics in debug builds, wraps in release builds); `as` casts; `bool`; `char` is one Unicode value; type inference and annotations. | Book 3.2; std primitive types |
| 2.3 | **Tuples and arrays** | Concept | Tuples (an item's name and price) and destructuring; arrays with a fixed length (the week's opening hours); indexing and the out-of-bounds panic. | Book 3.2 |
| 2.4 | **Functions** | Concept | `fn`, typed parameters, return types; statements vs. expressions (a block's last line without `;` is its value); the "mismatched types" error from one extra `;`; comments. | Book 3.3, 3.4 |
| 2.5 | **Control flow** | Concept | `if` as an expression (a discount); `loop` with a `break` value, `while`, `for` over ranges and arrays; loop labels. | Book 3.5 |
| 2.6 | **Project: the price calculator** | Project | Print the menu, read an item number and a quantity from the keyboard, print the price; `read_line`, `trim().parse()` and `expect` explained in one sentence each, with a pointer to 6.2 (the Book's chapter 2 does the same). | Book 2 |

#### 3. Ownership
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 3.1 | **The stack and the heap** | Concept | Why every language must decide when memory is freed (by hand, a garbage collector, or ownership); stack and heap in plain words; `String` (on the heap, can grow) vs. a string literal. | Book 4.1 |
| 3.2 | **Ownership** | Concept | The three ownership rules; scope and dropping; a move (stepped diagram) and the real "borrow of moved value" error; `clone`; `Copy` types; ownership through function calls. | Book 4.1 |
| 3.3 | **References and borrowing** | Concept | `&` and `&mut`; many readers or one writer; the bug this prevents (the till changing an order while the receipt reads it); dangling references refused at compile time. | Book 4.2 |
| 3.4 | **Slices** | Concept | A view into part of a collection; `&str` and `&[T]`; ranges count bytes; why functions should take `&str`. | Book 4.3 |
| 3.5 | **Borrow checker errors** | Fix it | Reading a Rust error (code, labels, `help:` lines, `rustc --explain`); five real errors from the till code: use after move, borrowing mutably while reading, two mutable borrows, returning a reference to a local, assigning twice to an immutable variable. | Book 4; Compiler Error Index |

#### 4. Structs and enums
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 4.1 | **Structs** | Concept | `struct MenuItem`; creating values, field init shorthand, update syntax; tuple structs (`Cents(u32)`) and unit structs; printing with `#[derive(Debug)]`, `{:?}`, `{:#?}` and `dbg!`. | Book 5.1, 5.2 |
| 4.2 | **Methods** | Concept | `impl` blocks; `&self`, `&mut self`, `self`; associated functions such as `MenuItem::new`; `Self`; automatic referencing with `.`. | Book 5.3 |
| 4.3 | **Enums** | Concept | `enum Size`; variants that carry data (a discount as a percentage or a fixed amount); methods on enums; `Option<T>` instead of null ("this item may not be on the menu"). | Book 6.1 |
| 4.4 | **The match expression** | Concept | `match` must cover every case (the real "non-exhaustive patterns" error); using the data inside a variant; matching `Option`; `_` as a catch-all. | Book 6.2 |
| 4.5 | **if let and let else** | Concept | Short forms when only one case matters; `let ... else` for an early return; let chains (Rust 1.88+, 2024 edition). | Book 6.3; Rust 1.88 release notes |

#### 5. Collections
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 5.1 | **Vectors** | Concept | `Vec<T>` for an order's lines; `vec!`, `push`, `[i]` vs. `.get(i)`; looping with `&` and `&mut`; why adding to a vector while holding a reference into it is refused; different kinds of values through an enum. | Book 8.1 |
| 5.2 | **Strings** | Concept | `String` vs. `&str`; building receipt lines with `push_str`, `+` and `format!`; UTF-8: "Café" is 4 characters but 5 bytes; why `s[0]` doesn't compile; `chars()` and `bytes()`; slicing through the middle of a character panics. | Book 8.2; std `String` |
| 5.3 | **Hash maps** | Concept | `HashMap` for stock levels; `insert`, `get`, the `entry` API to count sales; who owns keys and values; iteration order is not fixed. | Book 8.3; std `HashMap` |

#### 6. Error handling
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 6.1 | **Panics** | Concept | `panic!` and what happens (message, unwinding, exit code); `RUST_BACKTRACE=1`; the panics already met (index, overflow, `expect`); when panicking is right and when it isn't. | Book 9.1, 9.3 |
| 6.2 | **Result and the ? operator** | Concept | `Result<T, E>`; `match` on `Ok` and `Err`; `unwrap` and `expect`; passing errors up with `?`; `?` with `Option`; `main` returning a `Result`. | Book 9.2 |
| 6.3 | **Project: the café till** | Project | Track 1 in one program: the menu as a vector of structs, sizes as an enum, stock in a hash map, orders from the keyboard, bad input handled with `Result`, a receipt aligned with `format!` widths. | Book 2–9 |

### Track 2: Real programs (intermediate)
*Split the till into a library and a command-line tool, make it generic, test it, and use the Rust
toolchain the way professionals do.*

#### 7. Packages and modules
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 7.1 | **Packages and crates** | Concept | Binary and library crates, packages, the crate root; `src/lib.rs` next to `src/main.rs`; why the café separates logic from keyboard and screen. | Book 7.1 |
| 7.2 | **Modules and privacy** | Concept | `mod`; private by default and `pub`; paths with `crate::`, `super::`, `self::`; public structs with private fields vs. enums; `use`, `as`, `pub use`. | Book 7.2–7.4 |
| 7.3 | **Modules in files** | How-to | Moving `menu` and `order` into their own files; folders for nested modules (`menu.rs` + `menu/` vs. `mod.rs`); `mod` declares a module, it doesn't import a file. | Book 7.5; Reference: modules |
| 7.4 | **Dependencies** | How-to | crates.io and docs.rs; `cargo add rand` for a random daily special; version requirements (`"0.10"` accepts compatible updates), `Cargo.lock`, `cargo update`; features in brief; publishing a crate in two sentences. | Book 2, 14.2; Cargo Book: dependencies |

#### 8. Generics and traits
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 8.1 | **Generics** | Concept | One function for many types (`cheapest<T>`); generic structs and enums (`Option<T>`, `Result<T, E>` revisited); generic methods; no run-time cost (monomorphization in plain words). | Book 10.1 |
| 8.2 | **Traits** | Concept | A `Priced` trait for menu items and combos; implementing it; default methods; you may implement a trait only if the trait or the type is yours. | Book 10.2 |
| 8.3 | **Trait bounds** | Concept | `impl Priced` as a parameter type, `<T: Priced>`, `+`, `where`; returning `impl Trait`; blanket implementations in brief. | Book 10.2 |
| 8.4 | **Standard library traits** | Concept | `Display` for a receipt line; `Debug`, `Clone` and `Copy`, `PartialEq`/`Eq`, `PartialOrd`/`Ord` (sorting the menu), `Hash`, `Default`; `From` and `Into`; which ones `derive` can write. | Book 10.2, App. C; std docs |
| 8.5 | **Custom error types** | Concept | An `OrderError` enum; implementing `Display` and `std::error::Error`; `From` so that `?` converts errors; `Box<dyn Error>` in short (explained in 17.1). | Book 9.2; std `Error` |

#### 9. Lifetimes
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 9.1 | **Lifetimes** | Concept | How the compiler makes sure a reference never outlives its data; annotations in function signatures (`fn cheaper<'a>(...) -> &'a MenuItem`); what `'a` promises and what it doesn't change. | Book 10.3 |
| 9.2 | **Lifetime elision and 'static** | Concept | Structs that hold references; the three elision rules that let you leave annotations out; `'static` and what it really means. | Book 10.3; Reference: lifetime elision |
| 9.3 | **Lifetime errors** | Fix it | Missing lifetime specifier, "does not live long enough", returning a reference to a local; when the fix is to own the data (`String`) instead. | Book 10.3; Compiler Error Index |

#### 10. Closures and iterators
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 10.1 | **Closures** | Concept | Functions without a name that capture their surroundings; capturing by reference, by mutable reference and with `move`; `Fn`, `FnMut`, `FnOnce`; sorting orders with `sort_by_key`. | Book 13.1 |
| 10.2 | **Iterators** | Concept | The `Iterator` trait and `next`; `iter`, `iter_mut`, `into_iter`; iterators are lazy; adapters vs. consumers. | Book 13.2 |
| 10.3 | **Iterator adapters** | How-to | The bill with `map`, `filter` and `sum`; `enumerate`, `zip`, `rev`, `take`, `fold`; `collect` into a `Vec` or a `HashMap`; `any`, `all`, `find`; loops vs. iterators as the Book's 13.4 explains it. | Book 13.2–13.4; std `Iterator` |

#### 11. Testing
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 11.1 | **Unit tests** | How-to | A `#[cfg(test)]` module, `#[test]`, `assert!`, `assert_eq!`, custom messages, `#[should_panic]`, tests that return `Result`; running some tests by name, `--show-output`, `#[ignore]`. | Book 11.1, 11.2 |
| 11.2 | **Integration and documentation tests** | How-to | The `tests/` folder tests the library from outside; why `main.rs` stays small; `///` comments with examples that `cargo test` runs; `cargo doc --open`. | Book 11.3, 14.2; rustdoc book |

#### 12. Tooling
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 12.1 | **Release profiles** | Concept | The `dev` and `release` profiles; `cargo build --release`; `opt-level`; overflow checks differ between them (back to 2.2); `[profile.*]` settings. | Book 14.1; Cargo Book: profiles |
| 12.2 | **Workspaces** | How-to | One repository with `cafe-core`, `cafe-cli` and later `cafe-server`; one `Cargo.lock` and one `target/`; path dependencies; `cargo install` in brief. | Book 14.3, 14.4 |
| 12.3 | **rustfmt and Clippy** | How-to | `cargo fmt`; `cargo clippy` and what a lint is; fixing real Clippy warnings in the till code; allowing a lint on purpose; rust-analyzer in the editor. | Book App. D; Clippy docs; rustc book: lints |

#### 13. Command-line programs
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 13.1 | **Arguments, files and exit codes** | How-to | `std::env::args`; reading the menu file with `fs::read_to_string`; environment variables with `env::var`; `eprintln!` (standard output vs. standard error); exit codes with `process::exit`. | Book 12.1–12.6; std `env`, `fs`, `process` |
| 13.2 | **Project: the café command-line tool** | Project | `cafe menu` and `cafe bill latte:2 croissant:1`: a library with a thin binary, the menu file parsed line by line, the error type from 8.5 with `?`, unit and integration tests, no Clippy warnings. | Book 12 |

### Track 3: Advanced Rust (advanced)
*Deep dives, picked as you need them. Chapter 14 comes before 15, and 15 before 16; chapters 17–19
can be taken any time after Track 2; chapter 20 needs 14 and 15.*

#### 14. Smart pointers
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 14.1 | **Box and Deref** | Concept | `Box<T>` stores a value on the heap; recursive types (a combo that contains other menu entries); the `Deref` trait and deref coercion. | Book 15.1, 15.2 |
| 14.2 | **The Drop trait** | Concept | Code that runs when a value goes out of scope (closing the till prints the day's total); drop order; `std::mem::drop`; why `.drop()` can't be called directly. | Book 15.3 |
| 14.3 | **Rc and Weak** | Concept | Several owners of one value (one menu shared by two tills) with `Rc<T>`; `Rc::clone` and the count; reference cycles leak memory; `Weak<T>` breaks them. | Book 15.4, 15.6 |
| 14.4 | **RefCell and interior mutability** | Concept | Changing data behind a shared reference; borrow rules checked while the program runs (and the panic when they're broken); `Rc<RefCell<T>>`; `Cell` in brief. | Book 15.5 |

#### 15. Concurrency
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 15.1 | **Threads** | Concept | Two baristas at once: `thread::spawn`, `join`, `move` closures and why the compiler asks for `move`; scoped threads (`thread::scope`) that borrow local data. | Book 16.1; std `thread` |
| 15.2 | **Channels** | How-to | The till sends order tickets to the kitchen thread with `mpsc::channel`; several tills with cloned senders; the kitchen loop ends when every sender is dropped. | Book 16.2 |
| 15.3 | **Mutex and Arc** | Concept | Shared stock with `Arc<Mutex<...>>`; the lock guard and when the lock is released; deadlocks are still possible; atomic types in brief. | Book 16.3; std `sync` |
| 15.4 | **Send and Sync** | Concept | Why an `Rc` can't move to another thread (the real compiler error) and an `Arc` can; what the two marker traits mean; Rust prevents data races, not every race condition. | Book 16.4; Rustonomicon: races |

#### 16. Async
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 16.1 | **Futures and async/await** | Concept | Waiting without blocking a thread (many web orders at once); `async fn` and `.await`; a future does nothing until it is awaited; the standard library has no async runtime; concurrency vs. parallelism. | Book 17.1, 17.6; Async Book |
| 16.2 | **Async with Tokio** | How-to | `#[tokio::main]`, `tokio::spawn`, `join!`, `sleep` and `timeout`; brewing several drinks concurrently; blocking calls inside async code and `spawn_blocking`. (Runtime: decision 2.) | Book 17.2, 17.3; Tokio docs |
| 16.3 | **The Future trait** | Concept | What `.await` does underneath: `Future`, `poll`, `Pin` in plain words; streams as async iterators; async functions in traits. | Book 17.4, 17.5 |

#### 17. Trait objects and patterns
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 17.1 | **Trait objects** | Concept | Is Rust object-oriented? (in brief); one list of different things that can all be priced (`Vec<Box<dyn Priced>>`); static vs. dynamic dispatch; dyn compatibility (formerly "object safety"); generics or trait objects: how to choose. | Book 18.2; Reference: traits |
| 17.2 | **Patterns** | Concept | Every place a pattern appears (`let`, parameters, `match`, `if let`, `while let`, `for`); refutable and irrefutable; destructuring nested structs and enums; ranges, `|`, guards, `@`, `..`. | Book 19 |
| 17.3 | **The state pattern** | Concept | An order's life (placed → paid → served) built two ways: states as trait objects, and states as types that the compiler checks; the trade-offs. | Book 18.3 |

#### 18. Advanced features
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 18.1 | **Advanced traits** | Concept | Associated types (`Iterator::Item`); operator overloading (`Add` for `Cents`); supertraits; the newtype pattern; fully qualified syntax. | Book 20.2 |
| 18.2 | **Advanced types and functions** | Concept | Type aliases; the never type `!` (fully stable since Rust 1.100); dynamically sized types and `Sized`; function pointers; returning closures. | Book 20.3, 20.4; Rust 1.100 release notes |
| 18.3 | **Macros** | Concept | Macros vs. functions; a `macro_rules!` macro for the menu; the three kinds of procedural macro (derive, attribute, function-like) and the ones already used (`#[derive]`, `#[tokio::main]`). | Book 20.5; Reference: macros |
| 18.4 | **Unsafe Rust** | Concept | What `unsafe` allows and what it doesn't switch off; raw pointers; calling C code through `extern` blocks (with the 2024 edition's rules); a safe API around unsafe code; Miri in brief. | Book 20.1; Rustonomicon; Edition Guide |

#### 19. Popular crates (decision 2)
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 19.1 | **Serde** | How-to | `#[derive(Serialize, Deserialize)]`; the menu file as JSON with `serde_json`; renamed fields; the error you get from bad JSON. | serde.rs; docs.rs `serde_json` |
| 19.2 | **Clap** | How-to | The 13.2 command-line tool rebuilt with clap's derive API: subcommands, options, a generated `--help`. | docs.rs `clap` (derive tutorial) |

#### 20. Final project
| # | Lesson | Kind | Content | Source |
|---|---|---|---|---|
| 20.1 | **A single-threaded web server** | How-to | `TcpListener`; reading an HTTP request line; sending back the menu page; why one slow request makes everyone wait. | Book 21.1 |
| 20.2 | **A thread pool** | How-to | A fixed number of worker threads fed through a channel (`Arc<Mutex<Receiver>>`); why not one thread per request. | Book 21.2 |
| 20.3 | **Project: the café order server** | Project | The menu page and an order route, stock shared between workers, graceful shutdown with `Drop`, tests for the library part, tried with `curl` and a browser. | Book 21.3 |

**Totals:**

| Track | Chapters | Lessons |
|---|---|---|
| 1. Foundations | 1–6 | 25 |
| 2. Real programs | 7–13 | 22 |
| 3. Advanced Rust | 14–20 | 23 |
| **Total** | **20** | **70** (about 9–10 hours with the hands-on parts) |

Every section of the Book has a lesson that covers it; Book 14.5 (custom Cargo commands) gets one
sentence in 12.2 and Book 18.1 (object-oriented features) a short section in 17.1; the appendices
are used as sources. Quiz: at least 8 questions per
chapter, about 200–220 in total. Glossary: about 150 terms in `content/glossary.json`.

---

## 5. How facts and code are checked (the "no-hallucination" contract)

**Sources, official ones only:** *The Rust Programming Language* (doc.rust-lang.org/book), *Rust by
Example*, *The Rust Reference*, the standard library docs, *The Cargo Book*, the rustup book, the
*Edition Guide*, the rustc and rustdoc books, the Compiler Error Index, the Clippy docs, the
*Rustonomicon*, the *Async Book*, the release notes and blog.rust-lang.org; for third-party crates
only their own docs (docs.rs, serde.rs, tokio.rs) for the exact version used. A claim no source
backs is left out.

**Checked today (2026-11-30):**

| Fact | Where |
|---|---|
| Latest stable Rust is **1.100.1** (2026-11-27; one regression fix); 1.100.0 came out 2026-11-12 | releases.html, blog.rust-lang.org |
| The Book "assumes you're using Rust 1.98.0 (released 2026-08-20) or later with `edition = "2024"`" | Book title page |
| Its chapters: 1–21 plus appendices A–G (the outline above follows them) | rust-lang/book `SUMMARY.md` |
| Edition 2024 was released with Rust 1.85.0 (2025-02-20); no newer edition announced | Edition Guide, blog |
| Let chains: stable in 1.88.0, **2024 edition only** | Rust 1.88.0 announcement |
| Never type `!` stable in 1.100.0; never-type fallback changed for editions before 2024 | Rust 1.100.0 announcement |
| The Reference now says **dyn compatible** ("formerly known as object safety") | Reference, *Traits* |
| Windows: `rustup-init.exe` (x64, ARM64, 32-bit); needs the MSVC build tools; rustup-init offers to install Visual Studio Community if missing; the GNU toolchain needs MSYS2 for many crates | rust-lang.org/tools/install, rustup book |
| macOS/Linux/WSL: `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \| sh`; check with `rustc --version` | install page, Book 1.1 |
| Crate versions: serde 1.0.229, serde_json 1.0.154, clap 4.6.10, tokio 1.54.1 (1.54.0 yanked), rand 0.10.4, trpl 0.3.0 | crates.io API |
| Trademark: "Rust" may be used to refer to the language; nothing may look official or endorsed by the Rust Project; the logos are CC-BY (credit, licence link, changes disclosed) | Rust Foundation trademark policy |

**This machine:** no Rust installed; Visual Studio Community 2019 with the C++ tools (MSVC 14.29)
and Windows SDK 10.0.19041 are present, which is what Rust's default Windows toolchain needs, so the
installer should not have to download Visual Studio. 61 GB free on C:.

**High-risk facts, checked at step 0 and again in each lesson that states them:** integer overflow
(panic in debug, wrap in release) and the `overflow-checks` setting; `cargo new` writes
`edition = "2024"`; exact compiler error texts and codes (from real runs only); `String::len` counts
bytes, `char` is four bytes; `HashMap` iteration order; `std::env::set_var` being `unsafe` in the
2024 edition (matters for 13.1 and tests); `unsafe extern` blocks and `#[unsafe(...)]` attributes in
the 2024 edition; `impl Trait` lifetime capture in 2024; when `#[expect]`, `thread::scope` and async
functions in traits were stabilized; rand 0.10's API for picking a random item; Tokio's features
and `#[tokio::main]` for 1.54; clap's `derive` feature; whether the Book's async chapter now uses
`trpl` 0.3; Rust's release cadence and 1.0 date as stated in the Book's appendix G.

**How lessons are checked (if Rust is installed, decision 1):**

- **Every code block is compiled and run** with stable Rust 1.100.x. The café code lives in a lab
  folder outside the course repo (`learning-portal/rust-lab/`, one Cargo project per chapter, never
  published, removed at the end). Each block is either part of a project that builds, runs and
  passes its tests, or a "doesn't compile" example whose error comes from a real run.
- **Output is real:** program output and compiler errors are copied from the run, as Windows prints
  them (`src\main.rs`, `target\debug\cafe.exe`; lesson 1.3 says once that macOS and Linux use `/`
  and no `.exe`). Two edits only: the project folder in `Compiling` lines becomes
  `C:\Users\you\projects\cafe`, and long errors stop after the part the lesson explains (only at the
  end, never in the middle; said once in 3.2), because rustc itself prints `...` for skipped lines.
- **A checker script** (`rust-lab/check_lesson.py`) extracts every `// src/main.rs` block of a
  lesson, compiles and runs it, and checks that the output block after it matches line by line, so a
  later Rust release can be re-checked in one command. Multi-file projects get their own check per
  chapter.
- **Lint- and format-clean:** every finished project passes `cargo fmt --check` and `cargo clippy`
  with no warnings, except where a lesson shows a warning on purpose.
- **No measured numbers:** no speeds, sizes or "X times faster" claims; performance is explained in
  the words of the docs (for example the Book's "zero-cost abstractions").
- **Behaviour claims** (when a value is dropped, what `move` captures, what `Mutex` guarantees) need
  a sentence in the Book, Reference or std docs, and a run that shows it where a run can.
- **Each lesson ends with *Going further*:** links to the official pages it is based on.
- **Quiz and glossary:** every question is checked against the lesson text; every glossary
  definition against the docs.
- Each chapter passes `npm run validate -- ../rust` (from `course-shell`), and every page is checked
  at 375 px. Other revamps share `course-shell`, so the preview runs from a **private detached
  course-shell worktree** (`course-shell-rust`, like Docker's), launch entry `rust-dev` on port
  **4210** (free today).

---

## 6. Steps (⏸ = stop for your review)

| Step | What | Result |
|---|---|---|
| 0 | Install Rust per decision 1; check the step-0 facts above; create the local repo `rust/` (branch `revamp/guided`) from the shell's guided example and the thin deploy workflow; the lab folder; private course-shell worktree and launch entry. | Rust 1.100 running; empty course scaffold |
| 1 ⏸ | `course.json` (`id: "rust"`, `format: "guided"`, 3 tracks, 4 kinds, `codeLanguages` rust, toml, bash, powershell, json, html, text; brand colour per decision 4); `revamp/outline.json` + `revamp/build.py` → `content/topics.json`, `revamp/OUTLINE.md`; authoring prompt `prompts/rust-authoring-prompt.md` with the high-risk checklist and "where volatile facts live". | You approve the outline as generated |
| 2 ⏸ | Two sample lessons: **3.2 Ownership** (a concept with a stepped diagram of a move and the real "borrow of moved value" error) and **1.3 Cargo projects** (a how-to with real `cargo` output). | You approve tone, length, visuals, code |
| 3 | Track 1 (chapters 1–6) with quiz and glossary per chapter; one commit per chapter. | 25 lessons |
| 4 ⏸ | Short check-in after Track 1. | Feedback applied |
| 5 | Track 2 (chapters 7–13), then Track 3 (chapters 14–20); one commit per chapter. | 45 more lessons |
| 6 | Quiz pass, glossary, home copy (badge, headline, featured lesson and code, quiz preview), README. | `validate --strict` passes |
| 7 ⏸ | Full check: every page at 375 px in light and dark, "Next" across every chapter, a quiz per track, the checker script re-run on all projects. | Ready to publish |
| 8 ⏸ | Publish: create `learn-with-will/rust` under the org, push, enable Pages (Actions), check the live site; portal card (lesson count, hours, logo per decision 4) through a temporary worktree of the portal repo; remove the launch entry, the course-shell worktree and the lab folder; keep or uninstall Rust (your call). | Live at `/rust/` |

No course-shell change is expected: Prism already has `rust` and `toml`, file tabs work for
`// src/main.rs` and `# Cargo.toml`. Docker's unmerged shell branch (`feature/extensionless-file-tabs`)
isn't needed here.

---

## 7. Decisions for you

1. **How the code is checked** (the big one).
   (a) **I install Rust with rustup**, recommended: `rustup-init.exe` from win.rustup.rs (the link on
   rust-lang.org/tools/install), stable MSVC toolchain using the Visual Studio 2019 C++ tools already
   on this machine; if the installer still wants to download Visual Studio, I stop and ask.
   (b) You install it yourself (same installer) and tell me when it's done.
   (c) Rust Playground only (play.rust-lang.org): real compiler output, but single files only, so
   no Cargo projects, tests or workspaces.
   (d) Docs only, as for Docker: not recommended, because Rust's compiler messages are a large part
   of learning it and can't be written from memory.
2. **Third-party crates.**
   (a) Standard library for everything except `rand` (7.4), Tokio for async (16.2), and chapter 19
   (Serde, Clap): recommended, because real Rust programs use these and each has its own docs.
   (b) Standard library only: async taught with the Book's own `trpl` crate, chapter 19 dropped
   (68 lessons).
   (c) More crates (anyhow/thiserror, an HTTP framework such as axum): a bigger course.
3. **Size:** 20 chapters / 70 lessons as above, or about 60 (fold 2.3 into 2.2, 9.2 into 9.1, 12.1
   into 12.2, 14.2 into 14.1, 16.3 into 16.1, 18.2 into 18.1, 20.1 into 20.2, and drop chapter 19).
4. **Brand colour and logo.** Rust has no brand colour to cite, so I propose a rust orange
   **#B7410E** (white text on it about 5.6 : 1). Logo on the portal card: (a) a simple custom mark,
   no trademark question, recommended; (b) the Rust logo, credited under CC-BY with any colour change
   disclosed. Either way the course says it is not affiliated with the Rust Project or the Rust
   Foundation.
5. **Running example:** Corner Café's till (matches the other courses), or something else?
