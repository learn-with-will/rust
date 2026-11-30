"""Regenerate the course's generated files from revamp/outline.json.

    python revamp/build.py

Writes content/topics.json and revamp/OUTLINE.md, and, when the per-chapter sources exist,
quiz/questions.json (from revamp/quiz/*.json) and content/glossary.json (from
revamp/glossary/*.json).

Checks: lesson slugs are unique, chapter ids are unique, every written lesson's front matter
(slug, topic, kind) matches the outline, and no lesson file is missing from the outline.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
KINDS = {"concept": "Concept", "task": "How-to", "build": "Project", "troubleshoot": "Fix it"}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    data = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip()
    return data


def main():
    outline = json.loads((ROOT / "revamp" / "outline.json").read_text(encoding="utf-8"))
    chapters = outline["chapters"]
    lessons = [(c, l) for c in chapters for l in c["lessons"]]
    errors = []

    slugs = [l["slug"] for _, l in lessons]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        errors.append(f"duplicate lesson slugs: {sorted(dupes)}")
    ids = [c["id"] for c in chapters]
    if len(ids) != len(set(ids)):
        errors.append("duplicate chapter id")

    lesson_dir = ROOT / "content" / "lessons"
    written = {p.stem for p in lesson_dir.glob("*.md")} if lesson_dir.exists() else set()
    for c, l in lessons:
        if l["slug"] not in written:
            continue
        fm = front_matter(lesson_dir / f"{l['slug']}.md")
        if fm.get("slug") != l["slug"]:
            errors.append(f"{l['slug']}.md: slug {fm.get('slug')} != file name")
        if fm.get("topic") != c["id"]:
            errors.append(f"{l['slug']}.md: topic {fm.get('topic')} != {c['id']}")
        if fm.get("kind") != l["kind"]:
            errors.append(f"{l['slug']}.md: kind {fm.get('kind')} != {l['kind']}")
    stray = written - set(slugs)
    if stray:
        errors.append(f"lesson files not in the outline: {sorted(stray)}")

    topics = [
        {"id": c["id"], "title": c["title"], "blurb": c["blurb"], "order": c["n"],
         "track": c["track"], "lessons": [l["slug"] for l in c["lessons"]]}
        for c in chapters
    ]
    write_json(ROOT / "content" / "topics.json", topics)

    quiz_dir = ROOT / "revamp" / "quiz"
    if quiz_dir.exists() and any(quiz_dir.glob("*.json")):
        order = {c["id"]: c["n"] for c in chapters}
        bank = []
        for f in sorted(quiz_dir.glob("*.json"), key=lambda p: order.get(p.stem, 99)):
            bank.extend(json.loads(f.read_text(encoding="utf-8")))
        write_json(ROOT / "quiz" / "questions.json", bank)
    gloss_dir = ROOT / "revamp" / "glossary"
    if gloss_dir.exists() and any(gloss_dir.glob("*.json")):
        terms = []
        for f in sorted(gloss_dir.glob("*.json")):
            terms.extend(json.loads(f.read_text(encoding="utf-8")))
        terms.sort(key=lambda t: t["term"].lower())
        write_json(ROOT / "content" / "glossary.json", terms)

    out = ["# Rust course outline", "",
           "Generated from `revamp/outline.json` by `revamp/build.py`. Status: ⬜ to write, ✅ written and checked.",
           "\"Source\" = the official pages the lesson is checked against (Book = *The Rust Programming Language*, Rust 1.98+, edition 2024).", ""]
    for t in outline["tracks"]:
        out += [f"## Track: {t['title']} ({t['level']})", "", f"_{t['blurb']}_", ""]
        for c in (c for c in chapters if c["track"] == t["id"]):
            out += [f"### {c['n']}. {c['title']}", "", f"_{c['blurb']}_", "",
                    "| # | Lesson | Slug | Kind | Content | Source | Status |",
                    "|---|---|---|---|---|---|---|"]
            for i, l in enumerate(c["lessons"], 1):
                status = "✅" if l["slug"] in written else "⬜"
                out.append(f"| {c['n']}.{i} | **{l['title']}** | `{l['slug']}` | {KINDS[l['kind']]} | {l['content']} | {l['source']} | {status} |")
            out.append("")
    out += [f"**{len(chapters)} chapters, {len(slugs)} lessons**, {len(written & set(slugs))} written."]
    (ROOT / "revamp" / "OUTLINE.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"{len(chapters)} chapters, {len(slugs)} lessons, {len(written & set(slugs))} written")


if __name__ == "__main__":
    main()
