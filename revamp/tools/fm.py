"""Set a front-matter field of a lesson, refusing values over the validator's limits.

    python fm.py <slug> <summary|goal> "new text"
"""
import pathlib
import re
import sys

slug, key, value = sys.argv[1:4]
if len(value) > 160:
    sys.exit(f"{key} is {len(value)} chars (max 160)")
p = pathlib.Path(__file__).resolve().parents[2] / "content" / "lessons" / f"{slug}.md"
t = p.read_text(encoding="utf-8")
t, n = re.subn(rf'^{key}: ".*"$', f'{key}: "{value}"', t, count=1, flags=re.M)
assert n == 1, "field not found"
p.write_text(t, encoding="utf-8")
print(f"{slug}: {key} set ({len(value)} chars)")
