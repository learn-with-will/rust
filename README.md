# Rust

A self-paced, content-only course on the Rust programming language, built on the shared
[course-shell](https://github.com/learn-with-will/course-shell) in its **guided** format: three tracks,
20 chapters and 70 lessons in a fixed order, from installing Rust to a multithreaded order server. One
running example, Corner Café's till, grows through the course: a single-file program, then a tested
library with a command-line tool, then an order server. Facts are checked against the official
documentation as of **Rust 1.100** and the **2024 edition**.

**Live:** <https://learn-with-will.github.io/rust/>

This course is not affiliated with or endorsed by the Rust Project or the Rust Foundation.

## Tracks

| Track | Chapters | Lessons |
|---|---|---|
| Foundations (beginner) | 1–6: Rust, basics, ownership, structs and enums, collections, error handling | 25 |
| Real programs (intermediate) | 7–13: modules, generics and traits, lifetimes, closures and iterators, testing, tooling, command-line programs | 22 |
| Advanced Rust (advanced) | 14–20: smart pointers, concurrency, async, trait objects and patterns, advanced features, popular crates, final project | 23 |

## Course layout

```text
course.json                    course metadata, tracks, lesson kinds, brand, home page copy
content/topics.json            the 20 chapters, in order, with their lessons (generated)
content/lessons/*.md           one lesson per file
content/glossary.json          terms and where each is defined (generated)
quiz/questions.json            practice questions (generated)
revamp/                        outline.json, build.py, quiz and glossary sources, the course plan
prompts/                       the authoring contract for this course
```

## Working on the course

```bash
git clone https://github.com/learn-with-will/course-shell.git ../course-shell
cd ../course-shell
npm ci
npm run dev -- ../rust                  # live preview
npm run validate -- ../rust --strict    # the check the deploy runs
```

After editing `revamp/outline.json`, `revamp/quiz/*.json` or `revamp/glossary/*.json`, run
`python revamp/build.py` in this folder to regenerate the generated files.

## Accuracy

Every code example was compiled and run with Rust 1.100.1 (stable, 2024 edition), and every program
output and compiler message in the lessons is copied from those runs (Windows paths, with a note for
macOS and Linux). Crate versions used: Tokio 1.54.1, Serde 1.0.229, serde_json 1.0.154, Clap 4.6.10,
rand 0.10.4. See `prompts/rust-authoring-prompt.md` for the rules and for where version-dependent facts
appear.
