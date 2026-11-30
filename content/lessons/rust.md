---
slug: rust
title: "Rust"
topic: rust
kind: concept
summary: "What Rust is: a compiled language that keeps memory safe without a garbage collector, with a strict compiler, editions and a release every six weeks."
goal: "Explain what a compiled language is, how Rust frees memory without a garbage collector, and what Rust versions and editions are."
requires: []
api: ["rustc"]
tags: [rust, compiler, memory-safety, editions, releases]
related: [installing-rust, cargo-projects, ownership]
---
## Why you need it

> **Key idea:** Rust lets you write **fast** programs that the compiler has already checked for a
> whole family of memory bugs.

Corner Café wants a new till program. It has three demands. It must be **fast**: at lunchtime
there is a queue, and nobody waits for a slow till. It must be **reliable**: a crash in the middle of
an order means a lost sale and an annoyed customer. And it must be **easy to change**: next month
the menu changes, and the person who updates the code shouldn't be afraid of breaking something.

The Rust Book describes Rust in the same terms: a language that "helps you write faster, more
reliable software". This course builds the café's till in Rust, one lesson at a time. This first
lesson explains what kind of language Rust is, so the rest makes sense.

## Compiled programs

> **Key idea:** a **compiler** turns your code into a program file before anything runs.

You write Rust as text, in files that end in `.rs`. A computer can't run that text directly.
Rust's compiler, called `rustc`, reads all of it and turns it into a program file: on Windows a
`.exe`, on macOS and Linux a file without an extension.

> **Compiler:** a program that reads source code and translates it into a program the computer
> can run. It also checks the code and refuses to translate it if it finds errors.

Two things follow from this:

- **You can hand the program to someone else.** The café's till computer doesn't need Rust
  installed to run the program you built; Rust is an ahead-of-time compiled language.
- **Many mistakes show up before the program runs.** If the compiler finds an error, there is no
  program yet, so the mistake can't reach a customer.

Languages such as Python or JavaScript work differently. There, a program called an interpreter
reads your code while it runs, and some mistakes only appear when that line is reached.

## Memory without a garbage collector

> **Key idea:** Rust frees memory with **rules checked while compiling**, not by a helper that runs
> alongside your program.

Every program uses the computer's memory: the till stores the current order, the menu, the
customer's name. When a piece of data isn't needed any more, its memory has to be given back.
Programming languages handle this in one of three ways:

| Approach | Who frees memory |
|---|---|
| Garbage collector | a helper that runs with the program |
| By hand | the programmer, in code |
| Ownership | rules the compiler checks |

Java, C#, Python and JavaScript use a garbage collector; C and C++ free memory by hand; Rust uses
ownership.

A **garbage collector** looks for data nobody uses any more and frees it, which costs time while
the program runs. Freeing memory **by hand** is fast, but people make mistakes: freeing too early,
freeing twice, or forgetting. These mistakes cause crashes and security holes.

Rust takes the third way. A set of rules called **ownership** decides exactly when each piece of
data is freed, and the compiler checks the rules. The Rust Book puts it this way: none of the
ownership features slow your program down while it runs. Chapter 3 teaches these rules; they are
the heart of Rust.

> **You might think:** Rust must have a garbage collector, since you never free memory yourself.
> **Actually:** Rust has **no** garbage collector. The compiler works out where each value is freed
> and puts that step into the program for you.

## The compiler as a helper

> **Key idea:** the Rust compiler is **strict**, and that strictness is the point.

The Book describes the compiler as a gatekeeper. It refuses to compile code with whole kinds of
bugs that other languages only catch through careful testing. That includes bugs that happen when
several parts of a program run at the same time.

At first that feels like the compiler is fighting you. In practice its error messages are very
detailed: they show the line, point at the problem and often suggest the fix. You'll read your
first one in lesson 1.3, and chapter 3 ends with a whole lesson on reading them.

The compiler can't catch everything. If the till adds a 10% discount where the café wanted 15%,
that is a logic mistake, and Rust compiles it happily. Tests catch those (chapter 11).

## Versions and editions

> **Key idea:** Rust gets a new **version** every six weeks and a new **edition** every few years.

**Versions.** A new stable Rust comes out every six weeks: 1.98, 1.99, 1.100, and so on. As of
this course, the newest is **Rust 1.100**. The Rust project's promise is "stability without
stagnation": updating should be painless, and code that compiled on an older stable Rust is meant
to keep compiling on a newer one. Besides *stable*, there are two other release
channels: *beta* (the next stable, being tested) and *nightly* (built every night, with
experimental features). This course uses stable only.

**Editions.** Some improvements would break old code, for example a new keyword that clashes with
a name someone already used. Rust collects such changes into an **edition** about every three
years. There are four: 2015, 2018, 2021 and 2024.

> **Edition:** a set of language rules a project chooses in its settings file. Newer editions can
> make changes that would break old code, so each project opts in.

Each project names its edition in its settings file, `Cargo.toml` (lesson 1.3). New projects get
2024, which this course uses. Every Rust compiler understands all the editions before it, and a
2024 project can use libraries written in older editions without trouble.

> **You might think:** the edition and the version are the same thing.
> **Actually:** the **version** is the compiler you installed (1.100); the **edition** is the set
> of rules your project asked for (2024). A new compiler supports every older edition.

## Common mistakes

- **Expecting Rust code to run like a script.** Rust code is compiled first; you run the program
  that comes out.
- **Thinking compiled means free of bugs.** The compiler stops memory mistakes and many others, but
  not wrong prices or wrong logic.
- **Mixing up versions and editions.** Updating Rust doesn't change your project's edition.
- **Installing nightly to learn.** Everything in this course works on stable Rust.

## Going further

- *The Rust Programming Language*, [Introduction](https://doc.rust-lang.org/book/ch00-00-introduction.html),
  [Appendix E: Editions](https://doc.rust-lang.org/book/appendix-05-editions.html) and
  [Appendix G: How Rust is Made](https://doc.rust-lang.org/book/appendix-07-nightly-rust.html)
- *The Rust Edition Guide*, [What are editions?](https://doc.rust-lang.org/edition-guide/editions/index.html)

## Recap

- Rust is compiled: `rustc` turns `.rs` files into a program that runs without Rust installed.
- Rust frees memory through ownership rules checked by the compiler, with no garbage collector.
- The compiler refuses code with many kinds of bugs and explains why, but it can't catch wrong
  logic.
- A new stable version arrives every six weeks; editions (2015, 2018, 2021, 2024) group changes
  that need an opt-in.

**You now know what kind of language Rust is.** Next, lesson 1.2 installs it on your computer.
