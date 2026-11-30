"""One-time generator for revamp/outline.json (edit outline.json directly afterwards).

    python revamp/make_outline.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

TRACKS = [
    ("foundations", "Foundations", "beginner",
     "From installing Rust to the café's till program: values, ownership, structs, enums, collections and errors. Read in order."),
    ("real-programs", "Real programs", "intermediate",
     "Split the till into a library and a command-line tool, make it generic, test it, and use the Rust toolchain the way professionals do."),
    ("advanced", "Advanced Rust", "advanced",
     "Deep dives, picked as you need them: smart pointers, concurrency, async, trait objects, macros and unsafe code, then the final project."),
]

# (chapter id, track, title, blurb, [(slug, title, kind, content, source)])
C, T, B, F = "concept", "task", "build", "troubleshoot"
CHAPTERS = [
    ("rust", "foundations", "Rust", "What Rust is, how to install it, and your first Cargo project.", [
        ("rust", "Rust", C, "A compiled language; memory safety without a garbage collector; the compiler as a strict helper; editions and the six-week release train.", "Book Introduction, App. E, App. G"),
        ("installing-rust", "Installing Rust", T, "rustup on Windows (Visual Studio C++ build tools), macOS and Linux; rustc --version, cargo --version; rustup update, rustup doc; rust-analyzer.", "Book 1.1; rust-lang.org/tools/install; rustup book"),
        ("cargo-projects", "Cargo projects", T, "cargo new; Cargo.toml and src/main.rs; fn main and println!; cargo run, build, check; target/ and Cargo.lock; rustc on its own.", "Book 1.2, 1.3; Cargo Book"),
    ]),
    ("basics", "foundations", "Basics", "Variables, types, functions and control flow: the building blocks of every Rust program.", [
        ("variables-and-mutability", "Variables and mutability", C, "let, immutable by default; mut; the error when you forget it; constants; shadowing vs. mut.", "Book 3.1"),
        ("scalar-types", "Numbers, booleans and characters", C, "Integer types; prices in cents, not floats; overflow (debug panics, release wraps); as casts; bool; char; type inference.", "Book 3.2; std primitive types"),
        ("tuples-and-arrays", "Tuples and arrays", C, "Tuples and destructuring; fixed-length arrays; indexing and the out-of-bounds panic.", "Book 3.2"),
        ("functions", "Functions", C, "fn, typed parameters, return types; statements vs. expressions; the mismatched-types error from an extra semicolon; comments.", "Book 3.3, 3.4"),
        ("control-flow", "Control flow", C, "if as an expression; loop with a break value, while, for over ranges and arrays; loop labels.", "Book 3.5"),
        ("price-calculator", "Project: the price calculator", B, "Print the menu, read an item number and a quantity from the keyboard, print the price.", "Book 2"),
    ]),
    ("ownership", "foundations", "Ownership", "How Rust frees memory without a garbage collector: ownership, borrowing and slices.", [
        ("stack-and-heap", "The stack and the heap", C, "Why a language must decide when memory is freed; stack and heap in plain words; String vs. a string literal.", "Book 4.1"),
        ("ownership", "Ownership", C, "The three ownership rules; scope and dropping; moves and the borrow-of-moved-value error; clone; Copy types; ownership through function calls.", "Book 4.1"),
        ("references-and-borrowing", "References and borrowing", C, "& and &mut; many readers or one writer; the bug this prevents; dangling references refused at compile time.", "Book 4.2"),
        ("slices", "Slices", C, "A view into part of a collection; &str and &[T]; ranges count bytes; why functions take &str.", "Book 4.3"),
        ("borrow-checker-errors", "Borrow checker errors", F, "Reading a Rust error; use after move, mutable borrow while reading, two mutable borrows, returning a reference to a local, assigning twice.", "Book 4; Compiler Error Index"),
    ]),
    ("structs-and-enums", "foundations", "Structs and enums", "Your own types: structs with methods, enums with data, and pattern matching.", [
        ("structs", "Structs", C, "struct MenuItem; field init shorthand, update syntax; tuple and unit structs; derive(Debug), {:?}, {:#?}, dbg!.", "Book 5.1, 5.2"),
        ("methods", "Methods", C, "impl blocks; &self, &mut self, self; associated functions; Self; automatic referencing.", "Book 5.3"),
        ("enums", "Enums", C, "enum Size; variants with data; methods on enums; Option<T> instead of null.", "Book 6.1"),
        ("match", "The match expression", C, "Exhaustive matching and the non-exhaustive-patterns error; binding variant data; matching Option; _ as a catch-all.", "Book 6.2"),
        ("if-let-and-let-else", "if let and let else", C, "Short forms when one case matters; let ... else for early returns; let chains (Rust 1.88+, edition 2024).", "Book 6.3; Rust 1.88 release notes"),
    ]),
    ("collections", "foundations", "Collections", "Vectors, strings and hash maps: storing many values that can grow.", [
        ("vectors", "Vectors", C, "Vec<T>; vec!, push, [i] vs. get; looping with & and &mut; why pushing while holding a reference is refused; an enum for mixed values.", "Book 8.1"),
        ("strings", "Strings", C, "String vs. &str; push_str, +, format!; UTF-8 (Café = 4 characters, 5 bytes); no indexing; chars() and bytes(); slicing inside a character panics.", "Book 8.2; std String"),
        ("hash-maps", "Hash maps", C, "HashMap for stock; insert, get, the entry API; ownership of keys and values; iteration order is not fixed.", "Book 8.3; std HashMap"),
    ]),
    ("error-handling", "foundations", "Error handling", "Panics for bugs, Result for everything that can go wrong, and the till project.", [
        ("panics", "Panics", C, "panic! and what happens; RUST_BACKTRACE=1; panics already met; when panicking is right.", "Book 9.1, 9.3"),
        ("result-and-question-mark", "Result and the ? operator", C, "Result<T, E>; match on Ok and Err; unwrap and expect; ? to pass errors up; ? with Option; main returning Result.", "Book 9.2"),
        ("cafe-till", "Project: the café till", B, "Track 1 in one program: menu, sizes, stock, orders from the keyboard, errors as Result, an aligned receipt.", "Book 2-9"),
    ]),
    ("packages-and-modules", "real-programs", "Packages and modules", "Organizing code into crates, modules and files, and using other people's crates.", [
        ("packages-and-crates", "Packages and crates", C, "Binary and library crates, packages, the crate root; src/lib.rs next to src/main.rs.", "Book 7.1"),
        ("modules-and-privacy", "Modules and privacy", C, "mod; private by default and pub; crate::, super::, self:: paths; struct fields vs. enum variants; use, as, pub use.", "Book 7.2-7.4"),
        ("modules-in-files", "Modules in files", T, "Moving modules into files; folders for nested modules; mod declares, it doesn't import.", "Book 7.5; Reference: modules"),
        ("dependencies", "Dependencies", T, "crates.io and docs.rs; cargo add rand; version requirements, Cargo.lock, cargo update; features; publishing in brief.", "Book 2, 14.2; Cargo Book"),
    ]),
    ("generics-and-traits", "real-programs", "Generics and traits", "Writing code once for many types, and describing shared behaviour.", [
        ("generics", "Generics", C, "Generic functions, structs, enums and methods; no run-time cost.", "Book 10.1"),
        ("traits", "Traits", C, "A Priced trait; implementing it; default methods; the orphan rule.", "Book 10.2"),
        ("trait-bounds", "Trait bounds", C, "impl Trait parameters, <T: Trait>, +, where; returning impl Trait; blanket implementations.", "Book 10.2"),
        ("standard-traits", "Standard library traits", C, "Display, Debug, Clone and Copy, PartialEq/Eq, PartialOrd/Ord, Hash, Default, From and Into; derive.", "Book 10.2, App. C; std docs"),
        ("custom-error-types", "Custom error types", C, "An OrderError enum; Display and std::error::Error; From for ?; Box<dyn Error> in short.", "Book 9.2; std Error"),
    ]),
    ("lifetimes", "real-programs", "Lifetimes", "How the compiler proves that every reference points at live data.", [
        ("lifetimes", "Lifetimes", C, "References never outlive their data; lifetime annotations in signatures; what 'a promises.", "Book 10.3"),
        ("lifetime-elision", "Lifetime elision and 'static", C, "Structs holding references; the three elision rules; what 'static really means.", "Book 10.3; Reference: lifetime elision"),
        ("lifetime-errors", "Lifetime errors", F, "Missing lifetime specifier, does not live long enough, returning a reference to a local; owning the data instead.", "Book 10.3; Compiler Error Index"),
    ]),
    ("closures-and-iterators", "real-programs", "Closures and iterators", "Functions as values, and processing collections step by step.", [
        ("closures", "Closures", C, "Capturing by reference, mutable reference and move; Fn, FnMut, FnOnce; sort_by_key.", "Book 13.1"),
        ("iterators", "Iterators", C, "The Iterator trait and next; iter, iter_mut, into_iter; laziness; adapters vs. consumers.", "Book 13.2"),
        ("iterator-adapters", "Iterator adapters", T, "The bill with map, filter, sum; enumerate, zip, rev, take, fold; collect; any, all, find; loops vs. iterators.", "Book 13.2-13.4; std Iterator"),
    ]),
    ("testing", "real-programs", "Testing", "Automated tests for the till: unit, integration and documentation tests.", [
        ("unit-tests", "Unit tests", T, "#[cfg(test)], #[test], assert!, assert_eq!, should_panic, Result tests; running some tests, --show-output, #[ignore].", "Book 11.1, 11.2"),
        ("integration-and-doc-tests", "Integration and documentation tests", T, "The tests/ folder; a thin main.rs; /// examples run by cargo test; cargo doc.", "Book 11.3, 14.2; rustdoc book"),
    ]),
    ("tooling", "real-programs", "Tooling", "Build profiles, workspaces, formatting and linting.", [
        ("release-profiles", "Release profiles", C, "dev and release; cargo build --release; opt-level; overflow checks; [profile.*].", "Book 14.1; Cargo Book: profiles"),
        ("workspaces", "Workspaces", T, "cafe-core, cafe-cli and cafe-server in one workspace; one Cargo.lock and target/; path dependencies; cargo install.", "Book 14.3, 14.4"),
        ("rustfmt-and-clippy", "rustfmt and Clippy", T, "cargo fmt; cargo clippy and lints; fixing real warnings; allowing a lint on purpose; rust-analyzer.", "Book App. D; Clippy docs; rustc book: lints"),
    ]),
    ("command-line-programs", "real-programs", "Command-line programs", "Arguments, files, standard error and exit codes, and the café's command-line tool.", [
        ("arguments-files-and-exit-codes", "Arguments, files and exit codes", T, "std::env::args; fs::read_to_string; env::var; eprintln!; process::exit.", "Book 12.1-12.6; std env, fs, process"),
        ("cafe-cli", "Project: the café command-line tool", B, "cafe menu and cafe bill: a library with a thin binary, a menu file, custom errors, tests, no Clippy warnings.", "Book 12"),
    ]),
    ("smart-pointers", "advanced", "Smart pointers", "Box, Drop, Rc, Weak and RefCell: ownership beyond one owner and one scope.", [
        ("box-and-deref", "Box and Deref", C, "Box<T> on the heap; recursive types; the Deref trait and deref coercion.", "Book 15.1, 15.2"),
        ("drop-trait", "The Drop trait", C, "Code that runs at the end of scope; drop order; std::mem::drop.", "Book 15.3"),
        ("rc-and-weak", "Rc and Weak", C, "Several owners with Rc<T>; the reference count; cycles leak; Weak<T>.", "Book 15.4, 15.6"),
        ("refcell", "RefCell and interior mutability", C, "Changing data behind a shared reference; borrow rules checked at run time; Rc<RefCell<T>>; Cell.", "Book 15.5"),
    ]),
    ("concurrency", "advanced", "Concurrency", "Threads, channels and shared state, checked by the compiler.", [
        ("threads", "Threads", C, "thread::spawn, join, move closures; scoped threads.", "Book 16.1; std thread"),
        ("channels", "Channels", T, "mpsc::channel from the till to the kitchen; several senders; the loop ends when senders are dropped.", "Book 16.2"),
        ("mutex-and-arc", "Mutex and Arc", C, "Arc<Mutex<...>> for shared stock; lock guards; deadlocks; atomics in brief.", "Book 16.3; std sync"),
        ("send-and-sync", "Send and Sync", C, "Why Rc can't cross threads and Arc can; the marker traits; data races vs. race conditions.", "Book 16.4; Rustonomicon: races"),
    ]),
    ("async", "advanced", "Async", "Waiting for many things at once without a thread for each.", [
        ("futures-and-async-await", "Futures and async/await", C, "async fn and .await; futures are lazy; no runtime in std; concurrency vs. parallelism.", "Book 17.1, 17.6; Async Book"),
        ("async-with-tokio", "Async with Tokio", T, "#[tokio::main], tokio::spawn, join!, sleep and timeout; blocking calls and spawn_blocking.", "Book 17.2, 17.3; Tokio docs"),
        ("future-trait", "The Future trait", C, "Future and poll; Pin in plain words; streams; async functions in traits.", "Book 17.4, 17.5"),
    ]),
    ("trait-objects-and-patterns", "advanced", "Trait objects and patterns", "Values of different types behind one trait, and every kind of pattern.", [
        ("trait-objects", "Trait objects", C, "Is Rust object-oriented?; Vec<Box<dyn Priced>>; static vs. dynamic dispatch; dyn compatibility; generics or trait objects.", "Book 18.1, 18.2; Reference: traits"),
        ("patterns", "Patterns", C, "Every place patterns appear; refutable and irrefutable; destructuring; ranges, |, guards, @, ..", "Book 19"),
        ("state-pattern", "The state pattern", C, "An order's life as trait-object states and as types the compiler checks; trade-offs.", "Book 18.3"),
    ]),
    ("advanced-features", "advanced", "Advanced features", "Advanced traits and types, macros, and unsafe Rust.", [
        ("advanced-traits", "Advanced traits", C, "Associated types; operator overloading; supertraits; the newtype pattern; fully qualified syntax.", "Book 20.2"),
        ("advanced-types-and-functions", "Advanced types and functions", C, "Type aliases; the never type (stable since 1.100); DSTs and Sized; function pointers; returning closures.", "Book 20.3, 20.4; Rust 1.100 release notes"),
        ("macros", "Macros", C, "Macros vs. functions; macro_rules!; derive, attribute and function-like procedural macros.", "Book 20.5; Reference: macros"),
        ("unsafe-rust", "Unsafe Rust", C, "What unsafe allows and doesn't switch off; raw pointers; unsafe extern blocks; safe APIs around unsafe code; Miri.", "Book 20.1; Rustonomicon; Edition Guide"),
    ]),
    ("popular-crates", "advanced", "Popular crates", "Two crates almost every Rust program uses: Serde and Clap.", [
        ("serde", "Serde", T, "derive(Serialize, Deserialize); the menu as JSON with serde_json; renamed fields; errors from bad JSON.", "serde.rs; docs.rs serde_json"),
        ("clap", "Clap", T, "The command-line tool rebuilt with clap's derive API: subcommands, options, generated --help.", "docs.rs clap"),
    ]),
    ("final-project", "advanced", "Final project", "A multithreaded order server for the café, built with the standard library only.", [
        ("single-threaded-server", "A single-threaded web server", T, "TcpListener; reading the request line; sending the menu page; why one slow request blocks everyone.", "Book 21.1"),
        ("thread-pool", "A thread pool", T, "Worker threads fed through a channel; Arc<Mutex<Receiver>>; why not a thread per request.", "Book 21.2"),
        ("cafe-order-server", "Project: the café order server", B, "Menu page and an order route, shared stock, graceful shutdown with Drop, tests, curl and a browser.", "Book 21.3"),
    ]),
]

outline = {
    "tracks": [{"id": i, "title": t, "level": lv, "blurb": b} for i, t, lv, b in TRACKS],
    "chapters": [
        {"n": n, "id": cid, "track": tr, "title": title, "blurb": blurb,
         "lessons": [{"slug": s, "title": lt, "kind": k, "content": c, "source": src}
                     for s, lt, k, c, src in lessons]}
        for n, (cid, tr, title, blurb, lessons) in enumerate(CHAPTERS, 1)
    ],
}
(ROOT / "revamp" / "outline.json").write_text(json.dumps(outline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(outline["chapters"]), "chapters,", sum(len(c["lessons"]) for c in outline["chapters"]), "lessons")
