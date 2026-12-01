# Rust Course: Authoring Contract (guided format)

Every lesson and quiz question in this course follows this contract. Facts below were checked on
**2026-11-30 / 2026-12-01** against **Rust 1.100.1** (stable, edition 2024), the Rust Book version that
assumes Rust 1.98+, the standard library documentation and the crates' own documentation. Re-check a
fact before editing a lesson that states it, and update the date here.

## Audience and format

- Learners who have written a little code in another language but never managed memory or used Rust.
  Every term is explained the first time it appears; a term taught later gets a pointer to its lesson.
- Guided format of the shared course shell: `content/topics.json` (chapters with `track`), one Markdown
  file per lesson, `content/glossary.json`, `quiz/questions.json` (at least 8 per chapter). There is no
  `legacy.json`: this is a new course.
- **Generated files** come from `revamp/outline.json`, `revamp/quiz/<chapter>.json` and
  `revamp/glossary/<chapter>.json`; run `python revamp/build.py` after editing them.
- Front matter: `slug`, `title` (a noun), `topic`, `kind` (`concept`, `task`, `build`,
  `troubleshoot`), `summary` and `goal` (≤160 chars), `requires` (≤4), `api` (≤3 items, no commas or `#`
  comment marks inside an item), `tags` (≤6), `related`.
- Sections: concept = `## Why you need it` … noun headings … `## Common mistakes` … `## Going further` …
  `## Recap` (last); task adds `## Try it`; build = `What you'll build / Steps / Check your work / Recap`
  with `**Step N. ...**` lines; troubleshoot = `What you see / Why it happens / How to fix it / Recap`
  (use `###` inside). Build and troubleshoot lessons have no "Going further".
- 900–1200 words. Each section opens with `> **Key idea:** … **bold word** …`; myths as
  `> **You might think:**` / `> **Actually:**`; close with "**You now know …** Next, lesson X …".
- Code blocks ≤25 lines including the first line, which names the file (`// src/main.rs`,
  `# Cargo.toml`, `// menu.json`). Several blocks for one file: `(continued)` appends,
  `(part n of N)` for programs checked in a lab project, `(excerpt)` for a fragment.
- At 375 px: no 3-column tables with code; long code paths go in lists; put a sentence between file
  blocks that would otherwise merge into one tab bar.

## Running example

**Corner Café's till**: `MenuItem { name, price_cents }` with prices as whole cents, `Size` enum, stock in
a `HashMap`; Track 2 makes it the `cafe` library with a `cafe menu|bill <file>` tool (menu file
`name,price` lines, `CafeError` enum, unit/integration/doc tests); Track 3 adds kitchen threads and
channels, shared stock in `Arc<Mutex<...>>`, Tokio tasks, and the `cafe-server` order server on
`127.0.0.1:7878` (thread pool, `GET /`, `GET /order?item=...`, graceful shutdown).

## Verification contract

- Every `// src/main.rs` (and multi-file) example is compiled and run with `revamp/tools/check.py`, which
  runs the `cargo` command shown before each output block and compares the output line by line.
  It ignores only run-dependent details: thread ids, timings, build hashes, the project folder.
- Compiler output is copied from real runs on Windows; the lessons say once that macOS and Linux show
  `/` and no `.exe`. Errors may be cut at the end, never in the middle.
- Project lessons (price calculator, café till, café CLI, the three server stages) come from lab
  programs (built outside this repo; their code is exactly the lesson's parts put together) that are rustfmt- and Clippy-clean and were run with real input (servers with `curl`).
- Any compiler warning an example produces is either shown and explained, or the example is changed.
- No speed numbers beyond the measured server timings, which name how they were measured.

## Where volatile facts live

| Fact | Lessons |
|---|---|
| Rust 1.100 as the current version; six-week releases; editions 2015–2024 | 1.1, 1.2 |
| Installer commands, Visual Studio C++ tools on Windows | 1.2 |
| Cargo output format (`Finished `dev` profile ...`), `Cargo.lock` | 1.3, 12.1 |
| Let chains: Rust 1.88, edition 2024 | 4.5 |
| HashMap randomly seeded (HashDoS) | 5.3 |
| rand 0.10 (`rand::random_range`) | 7.4 |
| Cargo 1.100 test binary paths (`target\debug\build\...`), merged doctests line | 11.1, 11.2 |
| `#[expect]` since 1.81; Clippy lint names | 12.3 |
| `resolver = "3"`, `cargo new` adding workspace members | 12.2 |
| `env::set_var` unsafe in edition 2024 | 13.1 |
| `thread::scope` since 1.63 | 15.1 |
| Tokio 1.54.1 APIs; async fn in traits since 1.75 | 16.1–16.3 |
| Never type fully stable since 1.100; `Infallible` alias | 18.2 |
| Edition 2024 unsafe rules (`unsafe extern`, `static mut` refs, `#[unsafe(...)]`) | 18.4, 13.1 |
| Serde 1.0.229 / serde_json 1.0.154 error texts; Clap 4.6.10 help output | 19.1, 19.2 |
| Reference term "dyn compatible" | 17.1 |
