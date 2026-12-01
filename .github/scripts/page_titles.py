#!/usr/bin/env python3
"""Show each page's title once on the website, with its subtitle under it.

Quartz prints the frontmatter title above the page, and the notes also start
with their own "# heading", so the website showed the title twice. This script
runs in CI on the build checkout, before Quartz, and for every page:

- removes the first "# heading" when it is the first line of the body;
- puts a subtitle paragraph in its place, taken from, in order:
  the frontmatter "subtitle"; the part of the heading after the title and a
  ":" or "—"; or, for glossary terms, the heading itself when it is a fuller
  name than the title (title "DMN", heading "Decision Model and Notation (DMN)").

The notes in the repository keep their headings, which Obsidian displays.

    python3 .github/scripts/page_titles.py [--dry-run] [vault-root]
"""
import argparse
import glob
import html
import json
import os
import re

SEPARATORS = (":", "—", " - ")


def field(frontmatter, key):
    m = re.search(rf"^{key}:\s*(.*)$", frontmatter, re.M)
    if not m:
        return None
    value = m.group(1).strip()
    if value.startswith('"'):
        return json.loads(value)
    if value.startswith("'"):
        return value[1:-1].replace("''", "'")
    return value or None


def plain(text):
    return re.sub(r"[`*_]", "", text).strip()


def inline_html(text):
    """Escape text for HTML, keeping `code` spans as <code>."""
    parts = re.split(r"(`[^`]*`)", text)
    return "".join(
        f"<code>{html.escape(p[1:-1])}</code>" if p.startswith("`") else html.escape(p)
        for p in parts
    )


def subtitle_for(title, heading, fm_subtitle, is_glossary):
    if fm_subtitle:
        return fm_subtitle
    if plain(heading).casefold() == plain(title).casefold():
        return None
    if plain(heading).casefold().startswith(plain(title).casefold()):
        rest = plain(heading)[len(plain(title)):].strip()
        for sep in SEPARATORS:
            if rest.startswith(sep.strip()):
                return rest[len(sep.strip()):].strip() or None
    if is_glossary:
        return heading
    return None


def process(path, rel):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    fm, start = (m.group(1), m.end()) if m else ("", 0)
    body = text[start:]
    h = re.match(r"\s*# (.+)\n", body)
    if not h:
        return None
    heading = h.group(1).strip()
    title = field(fm, "title") or os.path.splitext(os.path.basename(path))[0]
    sub = subtitle_for(title, heading, field(fm, "subtitle"), rel.startswith("glossary" + os.sep))
    replacement = f'\n<p class="page-subtitle">{inline_html(sub)}</p>\n' if sub else "\n"
    return text[:start] + replacement + body[h.end():], sub


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--dry-run", action="store_true", help="print subtitles without writing")
    args = ap.parse_args()
    changed = 0
    for path in sorted(glob.glob(os.path.join(args.root, "**", "*.md"), recursive=True)):
        rel = os.path.relpath(path, args.root)
        if rel.startswith(("templates", ".", "quartz")):
            continue
        result = process(path, rel)
        if result is None:
            continue
        new, sub = result
        changed += 1
        if args.dry_run:
            print(f"{rel}: {sub or '(no subtitle)'}")
        else:
            open(path, "w", encoding="utf-8").write(new)
    print(f"{changed} page headings replaced")


if __name__ == "__main__":
    main()
