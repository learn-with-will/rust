---
slug: installing-rust
title: "Installing Rust"
topic: rust
kind: task
summary: "Install Rust with rustup on Windows, macOS or Linux, check it works, keep it up to date, and set up your editor."
goal: "Install Rust with rustup, check the install with rustc --version and cargo --version, update with rustup update, and open the offline docs."
requires: [rust]
api: ["rustup", "rustc --version", "rustup update"]
tags: [install, rustup, toolchain, editor]
related: [cargo-projects]
---
## Why you need it

> **Key idea:** one installer, **rustup**, gives you the compiler, Cargo and the tools that come
> with them.

Before the café's till program can exist, your computer needs Rust. You don't download the
compiler on its own: the Rust project's own installer, rustup, sets up everything this course uses
and keeps it up to date later.

> **rustup:** the official tool for installing Rust and switching between Rust versions. It
> installs a **toolchain**: the compiler `rustc`, the build tool Cargo, the standard library and
> its documentation, and a few helper tools.

## Try it

You need an internet connection. Follow the part for your system, then everyone continues at
step 2.

**Step 1 on Windows.** Open https://www.rust-lang.org/tools/install, download `rustup-init.exe`
(the x64 version for most computers; there are also ARM64 and 32-bit versions) and run it.

Rust on Windows needs the **Microsoft C++ build tools** from Visual Studio, which provide a
**linker**. If they aren't installed, the installer offers to install Visual Studio Community for
you; accept it. If you already have Visual Studio with the C++ tools, it uses those. Then accept
the default installation.

> **Linker:** a program that joins the pieces the compiler produces, and the system libraries
> they use, into one program file.

**Step 1 on macOS or Linux.** Open a terminal and run the command from the install page:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

It downloads the rustup installer and runs it. Accept the default installation. When it finishes,
it prints:

```text
Rust is installed now. Great!
```

Rust also needs a linker here, which most systems already have. If you later get linker errors,
install a C compiler: on macOS run `xcode-select --install`; on Ubuntu, install the
`build-essential` package; on other Linux systems, GCC or Clang from your distribution.

**Step 2. Open a new terminal.** The installer adds the folder with `rustc`, `cargo` and `rustup`
to your `PATH` (on Windows it is `%USERPROFILE%\.cargo\bin`, on macOS and Linux
`~/.cargo/bin`). Terminals that were already open don't see that change, so open a fresh one.

**Step 3. Check the install.**

```bash
rustc --version
cargo --version
```

```text
rustc 1.100.1 (20ddd0171 2026-11-25)
cargo 1.100.1 (3acc79c0c 2026-11-05)
```

Each line shows the version, a short code that identifies the exact build, and its date. Your
numbers will be the newest stable release on the day you install. Anything from 1.100 on works for
this course.

**Step 4. Open the offline documentation.**

```bash
rustup doc
```

This opens Rust's documentation in your browser, straight from your disk: the Rust Book, the
standard library reference and more. `rustup doc --book` opens the Book directly. It is handy
when you're offline, and it always matches the Rust version you have.

## What you installed

> **Key idea:** a **toolchain** is a matching set of tools for one Rust version.

The default installation contains:

| Part | What it is for |
|---|---|
| `rustc` | the compiler |
| `cargo` | creating, building and running projects (lesson 1.3) |
| standard library | ready-made code every program can use |
| docs | the offline documentation from step 4 |
| `rustfmt` | formats code the standard way (lesson 12.3) |
| `clippy` | points out common mistakes (lesson 12.3) |

`rustup show` lists the toolchain you are using. On Windows its name ends in `-msvc`, the
Visual Studio-based setup from step 1.

## Keeping Rust up to date

> **Key idea:** `rustup update` gets each new stable release, **every six weeks**.

```bash
rustup update
```

When you're already on the newest version, it says so:

```text
  stable-x86_64-pc-windows-msvc unchanged - rustc 1.100.1 (20ddd0171 2026-11-25)
```

On macOS or Linux the name in that line usually ends in `apple-darwin` or `unknown-linux-gnu`
instead.
To remove Rust and rustup completely, `rustup self uninstall` does it in one step.

## Your editor

> **Key idea:** the **rust-analyzer** extension shows the compiler's opinion while you type.

Any text editor can edit `.rs` files. For a much nicer experience, the Rust community recommends
**rust-analyzer**: a tool that editors use to understand Rust code. In Visual Studio Code, install
the *rust-analyzer* extension; other editors have their own plugins, listed on the rust-analyzer
website. It gives you completion as you type, jump-to-definition, and errors underlined in the
editor before you build.

## Common mistakes

- **Using a terminal that was open during the install.** It reports that `cargo` or `rustc` is not
  recognized. Close it and open a new one.
- **Skipping the C++ build tools on Windows.** Programs then fail at the linking step. Run the
  installer again, or install Visual Studio's "Desktop development with C++".
- **Installing Rust in Windows and expecting it inside WSL.** WSL is a separate Linux system; if you
  work there, run the macOS/Linux command inside it.
- **Installing Rust another way, then also rustup.** Two copies on the `PATH` make it unclear which
  one runs. Use rustup alone.

## Going further

- *The Rust Programming Language*, [Installation](https://doc.rust-lang.org/book/ch01-01-installation.html)
- [Install Rust](https://www.rust-lang.org/tools/install) on rust-lang.org
- *The rustup book*, [Windows and MSVC](https://rust-lang.github.io/rustup/installation/windows-msvc.html)
- [rust-analyzer](https://rust-analyzer.github.io/), and the Book's
  [Appendix D: Useful Development Tools](https://doc.rust-lang.org/book/appendix-04-useful-development-tools.html)

## Recap

- rustup installs a toolchain: `rustc`, `cargo`, the standard library, docs, `rustfmt` and Clippy.
- Windows needs the Visual Studio C++ build tools; macOS and Linux need a linker, usually present.
- After installing, open a new terminal and check with `rustc --version` and `cargo --version`.
- `rustup update` installs new releases; `rustup doc` opens the documentation offline.
- The rust-analyzer extension brings the compiler's checks into your editor.

**You now have Rust installed and ready.** Next, lesson 1.3 uses Cargo to create the café's first
program.
