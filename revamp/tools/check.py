"""Check a lesson's code against real runs (successor of check_lesson.py).

    python revamp/tools/check.py content/lessons/*.md   (from the course folder; needs Rust 1.100+)

How it reads a lesson, top to bottom:
- A code block whose first line names a file (`// src/lib.rs`, `# Cargo.toml`, `// tests/menu.rs`,
  `// cafe-core/src/lib.rs`) is written to that path in the lesson's scratch folder
  (_check/<lesson>/), replacing an earlier version of the same file. Without a Cargo.toml block, a
  default package `cafe` (edition 2024) is used. Headers with "(part n of N)" or
  "(reads the keyboard)" are skipped: those programs are checked in their own lab projects.
- A `// src/main.rs` block that follows an output block starts a fresh project, so independent
  single-file examples don't mix (unless the lesson has other files: then it only replaces main.rs).
- A ```text block right after a code block is expected output. The command is the last `cargo ...`
  line of the nearest bash/powershell block above it, if that block comes after the last file block;
  otherwise `cargo run -q`. Every line of the text block must appear in the output, in order.
- Normalized before comparing: thread ids in panic messages, durations (`in 0.34s`,
  `finished in 0.00s`), and the scratch folder path (shown in lessons as C:\\Users\\you\\projects\\cafe).
- Any compiler warning not shown in the lesson's text block fails the check.
"""
import os
import pathlib
import shlex
import re
import shutil
import subprocess
import sys

LAB = pathlib.Path(__file__).resolve().parent
FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.S | re.M)
HEADER = re.compile(r"^(?://|#) ([\w./-]+\.(?:rs|toml|txt|csv|json|md)|Cargo\.toml)(.*)$")
# Output blocks that show the result of a change described in prose, not of the code above them.
# They were copied from a real run of that change; listed here as (lesson, fence index).
PROSE_CHANGES = {
    ("cargo-projects", 8),  # step 6: "delete the semicolon" error
    ("workspaces", 6),  # a folder layout, not program output
}
# Project lessons whose code is split into "(part n of N)" blocks: checked in their lab projects
# (price-calculator, cafe-till, cafe-cli), not by this script.
SKIP_LESSONS = {"price-calculator", "cafe-till", "cafe-cli", "single-threaded-server", "thread-pool", "cafe-order-server"}
# Output of several threads, whose line order varies from run to run (the lessons say so):
# every expected line must appear, in any order. (lesson, fence index)
UNORDERED = {
    ("threads", 1),
    ("channels", 5),
}
DEFAULT_TOML = '[package]\nname = "cafe"\nversion = "0.1.0"\nedition = "2024"\n\n[dependencies]\n'


def norm(s, folder):
    s = s.rstrip()
    s = re.sub(r"thread '([^']+)' \(\d+\)", r"thread '\1' (N)", s)
    s = re.sub(r"-[0-9a-f]{16}(\.exe)?\b", "-HASH", s)
    s = re.sub(r"([\\/])[0-9a-f]{16}([\\/])", r"\1HASH\2", s)
    s = re.sub(r"\b(?:in|finished in|took) \d+(?:\.\d+)?m?s\b", "in Ns", s)
    if folder:
        s = s.replace(str(folder), "C:\\Users\\you\\projects\\cafe")
    s = s.replace("C:\\Users\\you\\projects\\cafe", "<DIR>")
    return s


def run(folder, command):
    if not (folder / "Cargo.toml").exists():
        (folder / "Cargo.toml").write_text(DEFAULT_TOML, encoding="utf-8")
    env = dict(os.environ)
    words = shlex.split(command)
    while words and re.fullmatch(r"[A-Z_]+=\S*", words[0]):
        name, value = words.pop(0).split("=", 1)
        env[name] = value
    p = subprocess.run(words, cwd=folder, env=env, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    return p.returncode, p.stdout


def check(path):
    if path.stem in SKIP_LESSONS:
        print(f"{path.stem}: skipped (checked in its lab project)")
        return 0
    md = path.read_text(encoding="utf-8")
    blocks = [(m.group(1), m.group(2)) for m in FENCE.finditer(md)]
    folder = LAB / "_check" / path.stem
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True, exist_ok=True)
    files = {}
    skipped = set()
    last_file_block = -1
    after_output = False
    bad = 0
    runs = 0
    for i, (lang, body) in enumerate(blocks):
        first = body.split("\n", 1)[0]
        h = HEADER.match(first)
        if h and lang != "text":
            rel, rest = h.group(1), h.group(2)
            if "part" in rest or "reads the keyboard" in rest or "excerpt" in rest:
                skipped.add(i)
                continue
            if rel == "src/main.rs" and after_output and "continued" not in rest and set(files) <= {"src/main.rs"}:
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir(parents=True, exist_ok=True)
                files = {}
            content = body.split("\n", 1)[1] if "\n" in body else ""
            if "continued" in rest:
                content = files.get(rel, "") + "\n" + content
            target = folder / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            files[rel] = content
            last_file_block = i
            after_output = False
            continue
        if lang != "text" or i == 0 or not files:
            continue
        prev_lang, prev_body = blocks[i - 1]
        if prev_lang == "text" or (i - 1) in skipped or (path.stem, i) in PROSE_CHANGES:
            continue
        command = "cargo run -q"
        for j in range(i - 1, last_file_block, -1):
            if blocks[j][0] == "bash":
                cargo = [l for l in blocks[j][1].splitlines() if "cargo " in l]
                if cargo:
                    command = cargo[-1]
                break
        rc, out = run(folder, command)
        runs += 1
        out_lines = [norm(l, folder) for l in out.splitlines()]
        status = "OK"
        pos = 0
        unordered = (path.stem, i) in UNORDERED
        remaining = list(out_lines)
        for want in (norm(l, None) for l in body.splitlines()):
            if not want.strip() or want.strip() == "...":
                continue
            if unordered:
                if want in remaining:
                    remaining.remove(want)
                else:
                    status = f"MISMATCH (unordered) at: {want!r}"
                    break
                continue
            while pos < len(out_lines) and out_lines[pos] != want:
                pos += 1
            if pos == len(out_lines):
                status = f"MISMATCH at: {want!r}"
                break
            pos += 1
        if status == "OK" and any(l.startswith("warning:") for l in out_lines) and "warning:" not in body:
            status = "WARNING (not shown in the lesson)"
        print(f"{path.stem} output {runs} [{command}]: exit {rc}, {status}")
        if status != "OK":
            bad += 1
            print("    --- actual output ---\n    " + "\n    ".join(out_lines))
        after_output = True
    return bad


def main():
    bad = sum(check(pathlib.Path(p)) for p in sys.argv[1:])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
